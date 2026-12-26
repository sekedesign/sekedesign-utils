"""
circularity.py — simplified material circularity indicator (MCI).

Inspired by the Ellen MacArthur Foundation MCI: tracks how much
of a product's mass comes from non-virgin feedstock and how much
is recovered at end-of-life, adjusted for useful life vs the
industry average. Score is 0–1; 1 = fully circular.

Simplified for screening — the full MCI adds utility-factor and
unrecoverable-waste nuance that real reporting needs.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class Circularity:
    """Fractions are 0–1, masses in kg."""

    mass_kg: float
    recycled_input: float      # share of mass from recycled/reused feedstock
    recyclable_output: float   # share recoverable at end-of-life
    lifetime_years: float
    industry_lifetime_years: float

    def virgin_mass(self) -> float:
        return self.mass_kg * (1.0 - self.recycled_input)

    def waste_mass(self) -> float:
        """Mass going to landfill/incineration at end-of-life."""
        return self.mass_kg * (1.0 - self.recyclable_output)

    def linear_flow_index(self) -> float:
        """Share of flow that is linear (virgin in + unrecovered out)."""
        flow = self.virgin_mass() + self.waste_mass()
        return min(1.0, flow / (2.0 * self.mass_kg))

    def utility_factor(self) -> float:
        """Longer life than industry norm pushes the score up."""
        ratio = self.lifetime_years / max(self.industry_lifetime_years, 1e-9)
        return min(1.0, 0.9 / ratio) if ratio else 0.0

    def score(self) -> float:
        raw = 1.0 - self.linear_flow_index() * self.utility_factor()
        return max(0.0, min(1.0, raw))

    def grade(self) -> str:
        s = self.score()
        if s >= 0.8: return "A — near-circular"
        if s >= 0.6: return "B — good"
        if s >= 0.4: return "C — mixed"
        if s >= 0.2: return "D — mostly linear"
        return "E — linear"


if __name__ == "__main__":
    c = Circularity(
        mass_kg=2.0,
        recycled_input=0.75,
        recyclable_output=0.90,
        lifetime_years=8,
        industry_lifetime_years=5,
    )
    print(f"MCI {c.score():.2f}  {c.grade()}")
    print(f"virgin {c.virgin_mass():.2f} kg, waste {c.waste_mass():.2f} kg")
