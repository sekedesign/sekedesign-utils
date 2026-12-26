# sekedesign-utils

Small dependency-free utilities for sustainable product engineering, from
[**sekedesign**](https://github.com/sekedesign) —
[sekedesign.com](https://sekedesign.com).

| file | what it is |
|---|---|
| [`materials.ts`](materials.ts) | Embodied-carbon factors (cradle-to-gate, ICE-style ballpark) — compare materials, score a swap |
| [`lca.py`](lca.py) | Screening-level lifecycle roll-up across the five stages, with freight legs and hotspot flag |
| [`bom.py`](bom.py) | BOM CSV → embodied-carbon roll-up, with overrideable factor table |
| [`circularity.py`](circularity.py) | Simplified material circularity indicator (EMF MCI-inspired), 0–1 score + grade |
| [`packaging.mjs`](packaging.mjs) | Fill ratio, void volume, material intensity, courier dimensional weight |
| [`payback.ts`](payback.ts) | Environmental payback — periods until a greener option breaks even (CO2e or kWh, no currency) |
| [`snap_fit.scad`](snap_fit.scad) | Parametric cantilever snap-fit joint — design-for-disassembly, tuned for FDM rPETG |

```python
from lca import Assessment, FreightLeg

a = Assessment(materials=4.2, manufacturing=1.1,
               freight=[FreightLeg(mass_kg=1.2, km=9000, mode="sea")],
               use_phase=2.8, end_of_life=-0.6)
print(a.report())
# stage            kg CO2e   share
# materials           4.20     55%
# ...
# hotspot: materials (55% of total)
```

Screening tools for early design decisions — use proper LCA databases
(ecoinvent, GaBi) and supplier EPDs before publishing numbers. MIT licensed.
