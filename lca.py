"""
lca.py — screening-level lifecycle assessment roll-up.

Sums kg CO2e across the five life-cycle stages and flags the
dominant one. Freight legs are converted from tonne-km with
DEFRA-style factors.

A screening tool for early design — use a proper LCA database
(ecoinvent, GaBi) and ISO 14040/44 before publishing numbers.
"""

from __future__ import annotations

from dataclasses import dataclass, field

# kg CO2e per tonne-km, DEFRA-style ballpark.
FREIGHT_FACTORS = {
    "air": 0.602,
    "van": 0.25,
    "hgv": 0.09,
    "rail": 0.028,
    "sea": 0.016,
}


@dataclass
class FreightLeg:
    mass_kg: float
    km: float
    mode: str  # key into FREIGHT_FACTORS


@dataclass
class Assessment:
    """All inputs in kg CO2e unless a FreightLeg."""

    materials: float = 0.0
    manufacturing: float = 0.0
    freight: list[FreightLeg] = field(default_factory=list)
    use_phase: float = 0.0      # lifetime energy/maintenance impact
    end_of_life: float = 0.0    # net: processing minus recycling credit

    def transport_co2e(self) -> float:
        total = 0.0
        for leg in self.freight:
            factor = FREIGHT_FACTORS.get(leg.mode)
            if factor is None:
                raise ValueError(f"unknown mode {leg.mode!r}")
            total += (leg.mass_kg / 1000.0) * leg.km * factor
        return total

    def stages(self) -> dict[str, float]:
        return {
            "materials": self.materials,
            "manufacturing": self.manufacturing,
            "transport": self.transport_co2e(),
            "use": self.use_phase,
            "end_of_life": self.end_of_life,
        }

    def total(self) -> float:
        return sum(self.stages().values())

    def hotspot(self) -> tuple[str, float]:
        """Dominant stage name and its share of the total."""
        stages = self.stages()
        name = max(stages, key=stages.get)
        total = self.total()
        return name, (stages[name] / total if total else 0.0)

    def report(self) -> str:
        lines = [f"{'stage':<16} kg CO2e   share"]
        total = self.total()
        for name, value in self.stages().items():
            share = value / total if total else 0.0
            lines.append(f"{name:<16} {value:>7.2f}   {share:>5.0%}")
        lines.append(f"{'TOTAL':<16} {total:>7.2f}")
        return "\n".join(lines)


if __name__ == "__main__":
    a = Assessment(
        materials=4.2,
        manufacturing=1.1,
        freight=[FreightLeg(mass_kg=1.2, km=9000, mode="sea")],
        use_phase=2.8,
        end_of_life=-0.6,
    )
    print(a.report())
    stage, share = a.hotspot()
    print(f"\nhotspot: {stage} ({share:.0%} of total)")
