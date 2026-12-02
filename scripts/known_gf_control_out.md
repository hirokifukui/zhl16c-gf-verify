# known_gf_control.py output

| model, GF | NDL at 15, 20, 30, 40, 50 m (min) | one constant GF within 0 / 1 / 2 / 3 whole minutes |
|---|---|---|
| ZH-L16C-GF, 85/85 | 71, 37, 15, 9, 6 | fit / fit / fit / fit |
| ZH-L16C-GF, 30/85 | 71, 37, 15, 9, 6 | fit / fit / fit / fit |
| ZH-L16B-GF, 85/85 | 80, 37, 15, 9, 6 | no fit / no fit / no fit / fit |
| ZH-L16B-GF, 30/85 | 80, 37, 15, 9, 6 | no fit / no fit / no fit / fit |

Constant GFs reproducing all five ZH-L16C-GF 85/85 NDLs with no error (intersection of [E_d(n), E_d(n+1))):

- reference protocol (1 bar, 0.1 bar/m): the set is [l, u) with l in [0.856122806, 0.856122807] and u in [0.859454899, 0.859454900] (enclosing interval [0.856122, 0.859455]); nominal 0.85 outside
- surface pressure and depth conversion of DecoTengu (1.01325 bar, 0.09985 bar/m): the set is [l, u) with l in [0.848748953, 0.848748954] and u in [0.850536034, 0.850536035] (enclosing interval [0.848748, 0.850537]); nominal 0.85 inside

DecoTengu's no-stop check (Engine._ndl_ascent) ascends to the surface with GF_high and checks the ceiling on arrival, so GF_low does not affect the NDLs.
