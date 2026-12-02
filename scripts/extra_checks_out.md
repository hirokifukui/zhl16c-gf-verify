# extra_checks.py output

## (1) DecoTengu reconstruction: destination vs departure move-permission rule

| rule | identical stop lists | official − reconstruction stop time (min) |
|---|---:|---|
| dest | 0/12 | +1 to +4 |
| depart | 4/12 | +0 to +2 |

| surface bar | bar/m | verdicts differing: dest reconstruction vs official | departure reconstruction vs official |
|---:|---:|---:|---:|
| 1 | 0.1 | 7/12 | 3/12 |
| 1 | 0.09985 | 8/12 | 2/12 |
| 1.01325 | 0.1 | 2/12 | 0/12 |
| 1.01325 | 0.09985 | 0/12 | 0/12 |

## (1b) 40/85, 30 plans (five profiles × six reconstructions), DecoTengu rule varied

| DecoTengu rule | g* > 0.85 | pair 40/85 violated | DecoTengu 45 m/30 min: g*, Hmin | 50 m/25 min: g*, Hmin |
|---|---:|---:|---|---|
| dest | 6 | 8 | 0.849227, 0.855648 | 0.848528, 0.854363 |
| depart | 8 | 8 | 0.852673, 0.852673 | 0.852953, 0.852953 |

## (2) Official DecoTengu 0.14.1 schedule, 30/70, 40 m/20 min

stops 18/1 15/1 12/2 9/4 6/7 3/20; anchor 18 m
g* = 0.690906201 (compartment 6, depth 0.0 m)
least compliant GF_high at GF_low 0.30 = 0.695152969 (binding: 3.0 m, compartment 4); rate condition holds: True
constant GF 0.693: comply; pair (0.30, 0.693): violate; generating pair (0.30, 0.70): comply

## (3) hwOS reconstruction, pair verdicts by scoring pressure map (schedules and anchors fixed)

| surface bar | bar/m | 30/70 | 40/85 | 50/80 | total | g* range at 40/85 |
|---:|---:|---:|---:|---:|---:|---|
| 1 | 0.1 | 5/5 | 5/5 | 5/5 | 15/15 | 0.863437–0.881486 |
| 1.01325 | 0.09985 | 5/5 | 5/5 | 5/5 | 15/15 | 0.855341–0.871863 |
| 1.01325 | 0.09807 | 0/5 | 0/5 | 0/5 | 0/15 | 0.834615–0.848440 |
