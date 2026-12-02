# Master OEM Appliance Manual Verification, Datum Conversion & Rough-In Gate Playbook

## 1. Primary-Source Hierarchy & Five Multi-Trade Traps
1. Require exact rating-plate model SKU and official **Installation Guide** before approving framing, cabinetry, or rough-ins.
2. Check (a) commercial gas range `1"` island trim -> noncombustible rear wall + low rear gas/electric pocket; (b) counter-depth fridge `>= 2"–4"` hinge-side wall clearance; (c) zero receptacles/valves directly behind `24"` dishwashers (place in adjacent sink cabinet); (d) stacked laundry open-door + `4"` rear vent depth (`~59"+`); and (e) explicit `H_subfloor = H_AFF + t` bare-subfloor conversion.
3. Project-specific appliance catalogs load dynamically from `work-control/project-context/*-appliances.json` via `scripts/appliance_clearance_crosscheck.py`.
