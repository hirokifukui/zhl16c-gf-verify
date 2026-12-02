# Supplementary File S6 — constant-GF sets of published NDL tables and measured no-stop times

Reference protocol: ZHL-16C 1b, N2 0.79, vapour 0.0627 bar, surface 1.0 bar, 10 m = 1 bar, surface equilibrium; common paths: descent 18 m/min, direct ascent 9 m/min. 'dwell' = tabulated time at depth; 'total' = from leaving the surface. 'DSAT (18/18)' uses the manufacturer's stated plan rates (descent and ascent 18 m/min). Each row gives the inner enclosure of the set [G_d(n), G_d(n+1)): the lower bound is the upper end of the 40-digit enclosure of G_d(n) rounded up, the upper bound the lower end of the enclosure of G_d(n+1) rounded down, with at least six decimals and more where needed to keep the printed set non-empty. 'cap' = display cap (one-sided). Minimax lines (including one for the 12 m and 18 m rows alone): smallest maximum absolute error in whole minutes achievable by one constant GF over the depth range, with the set of such GFs.


## PZ+ — convention: dwell (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 217 | 0.681664 | 0.682603 |
| 12 | 115 | 0.815026 | 0.818008 |
| 15 | 68 | 0.832547 | 0.841210 |
| 18 | 50 | 0.890073 | 0.901081 |
| 21 | 36 | 0.911833 | 0.925559 |
| 24 | 27 | 0.922792 | 0.938055 |
| 27 | 20 | 0.909621 | 0.934360 |
| 30 | 16 | 0.906116 | 0.939649 |
| 33 | 13 | 0.915306 | 0.946057 |
| 36 | 10 | 0.890882 | 0.932852 |
| 39 | 9 | 0.927819 | 0.975653 |
| 42 | 8 | 0.955692 | 1.009890 |
| 45 | 6 | 0.907528 | 0.974153 |
| 48 | 6 | 0.982823 | 1.051388 |
| 51 | 5 | 0.981284 | 1.057933 |
| 54 | 5 | 1.054479 | 1.132782 |
| 57 | 5 | 1.127550 | 1.207298 |
certified disjoint depth pairs (no common constant GF): 101 of 136; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 6 min
minimax |error| with one constant GF, 9–57 m: 28 min (GF in [0.705262, 0.711222))
minimax |error| with one constant GF, 12–57 m: 6 min (GF in [0.832996, 0.834818))
minimax |error| with one constant GF, 12–48 m: 6 min (GF in [0.832996, 0.834818))
minimax |error| with one constant GF, 12–33 m: 6 min (GF in [0.832996, 0.834818))

## PZ+ — convention: total (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 217 | 0.681189 | 0.682135 |
| 12 | 115 | 0.813007 | 0.816025 |
| 15 | 68 | 0.825206 | 0.834001 |
| 18 | 50 | 0.878778 | 0.890072 |
| 21 | 36 | 0.895153 | 0.909493 |
| 24 | 27 | 0.901076 | 0.917511 |
| 27 | 20 | 0.869840 | 0.896725 |
| 30 | 16 | 0.860762 | 0.886578 |
| 33 | 13 | 0.851519 | 0.887564 |
| 36 | 10 | 0.795201 | 0.845112 |
| 39 | 9 | 0.808797 | 0.866510 |
| 42 | 8 | 0.809379 | 0.875720 |
| 45 | 6 | 0.713375 | 0.796114 |
| 48 | 6 | 0.768093 | 0.854479 |
| 51 | 5 | 0.724312 | 0.822289 |
| 54 | 5 | 0.774417 | 0.875965 |
| 57 | 5 | 0.824195 | 0.929121 |
certified disjoint depth pairs (no common constant GF): 77 of 136; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 6 min
minimax |error| with one constant GF, 9–57 m: 27 min (GF in [0.706923, 0.709223))
minimax |error| with one constant GF, 12–57 m: 6 min (GF in [0.823802, 0.833039))
minimax |error| with one constant GF, 12–48 m: 6 min (GF in [0.823802, 0.833039))
minimax |error| with one constant GF, 12–33 m: 6 min (GF in [0.823802, 0.833039))

## IQ-1204 SF0 — convention: dwell (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 200 | 0.663695 | cap |
| 12 | 104 | 0.778385 | 0.782024 |
| 15 | 66 | 0.815999 | 0.823723 |
| 18 | 46 | 0.850383 | 0.858599 |
| 21 | 35 | 0.897581 | 0.911832 |
| 24 | 25 | 0.889601 | 0.906655 |
| 27 | 20 | 0.909621 | 0.934360 |
| 30 | 16 | 0.906116 | 0.939649 |
| 33 | 14 | 0.946058 | 0.978011 |
| 36 | 11 | 0.932853 | 0.971339 |
| 39 | 9 | 0.927819 | 0.975653 |
| 42 | 8 | 0.955692 | 1.009890 |
| 45 | 7 | 0.974154 | 1.035249 |
| 48 | 6 | 0.982823 | 1.051388 |
certified disjoint depth pairs (no common constant GF): 58 of 91; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 6 min
minimax |error| with one constant GF, 9–48 m: 7 min (GF in [0.800531, 0.805744))
minimax |error| with one constant GF, 12–48 m: 7 min (GF in [0.800531, 0.805744))
minimax |error| with one constant GF, 12–48 m: 7 min (GF in [0.800531, 0.805744))
minimax |error| with one constant GF, 12–33 m: 7 min (GF in [0.800531, 0.805744))

## IQ-1204 SF0 — convention: total (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 200 | 0.663105 | cap |
| 12 | 104 | 0.775921 | 0.779605 |
| 15 | 66 | 0.810753 | 0.817034 |
| 18 | 46 | 0.841853 | 0.850382 |
| 21 | 35 | 0.880265 | 0.895152 |
| 24 | 25 | 0.865339 | 0.883702 |
| 27 | 20 | 0.869840 | 0.896725 |
| 30 | 16 | 0.860762 | 0.886578 |
| 33 | 14 | 0.887565 | 0.920618 |
| 36 | 11 | 0.845113 | 0.890881 |
| 39 | 9 | 0.808797 | 0.866510 |
| 42 | 8 | 0.809379 | 0.875720 |
| 45 | 7 | 0.796115 | 0.871986 |
| 48 | 6 | 0.768093 | 0.854479 |
certified disjoint depth pairs (no common constant GF): 37 of 91; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 5 min
minimax |error| with one constant GF, 9–48 m: 6 min (GF in [0.798305, 0.800366))
minimax |error| with one constant GF, 12–48 m: 6 min (GF in [0.798305, 0.800366))
minimax |error| with one constant GF, 12–48 m: 6 min (GF in [0.798305, 0.800366))
minimax |error| with one constant GF, 12–33 m: 6 min (GF in [0.798305, 0.800366))

## IQ-1204 SF1 — convention: dwell (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 200 | 0.663695 | cap |
| 12 | 95 | 0.742478 | 0.746762 |
| 15 | 60 | 0.775597 | 0.782769 |
| 18 | 44 | 0.832996 | 0.841852 |
| 21 | 33 | 0.867425 | 0.882784 |
| 24 | 23 | 0.852518 | 0.871573 |
| 27 | 19 | 0.883469 | 0.909620 |
| 30 | 16 | 0.906116 | 0.939649 |
| 33 | 13 | 0.915306 | 0.946057 |
| 36 | 11 | 0.932853 | 0.971339 |
| 39 | 9 | 0.927819 | 0.975653 |
| 42 | 8 | 0.955692 | 1.009890 |
| 45 | 7 | 0.974154 | 1.035249 |
| 48 | 6 | 0.982823 | 1.051388 |
certified disjoint depth pairs (no common constant GF): 64 of 91; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 7 min
minimax |error| with one constant GF, 9–48 m: 7 min (GF in [0.772415, 0.774677))
minimax |error| with one constant GF, 12–48 m: 7 min (GF in [0.772415, 0.774677))
minimax |error| with one constant GF, 12–48 m: 7 min (GF in [0.772415, 0.774677))
minimax |error| with one constant GF, 12–33 m: 7 min (GF in [0.772415, 0.774677))

## IQ-1204 SF1 — convention: total (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 200 | 0.663105 | cap |
| 12 | 95 | 0.739578 | 0.743914 |
| 15 | 60 | 0.769477 | 0.776804 |
| 18 | 44 | 0.823802 | 0.832995 |
| 21 | 33 | 0.848761 | 0.864807 |
| 24 | 23 | 0.825410 | 0.845927 |
| 27 | 19 | 0.841420 | 0.869839 |
| 30 | 16 | 0.860762 | 0.886578 |
| 33 | 13 | 0.851519 | 0.887564 |
| 36 | 11 | 0.845113 | 0.890881 |
| 39 | 9 | 0.808797 | 0.866510 |
| 42 | 8 | 0.809379 | 0.875720 |
| 45 | 7 | 0.796115 | 0.871986 |
| 48 | 6 | 0.768093 | 0.854479 |
certified disjoint depth pairs (no common constant GF): 31 of 91; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 6 min
minimax |error| with one constant GF, 9–48 m: 7 min (GF in [0.754515, 0.772168))
minimax |error| with one constant GF, 12–48 m: 7 min (GF in [0.754515, 0.772168))
minimax |error| with one constant GF, 12–48 m: 7 min (GF in [0.754515, 0.772168))
minimax |error| with one constant GF, 12–33 m: 7 min (GF in [0.754515, 0.772168))

## IQ-1204 SF2 — convention: dwell (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 180 | 0.636903 | 0.638410 |
| 12 | 80 | 0.667971 | 0.673591 |
| 15 | 52 | 0.711073 | 0.719881 |
| 18 | 39 | 0.783379 | 0.794059 |
| 21 | 30 | 0.825695 | 0.837267 |
| 24 | 22 | 0.832376 | 0.852517 |
| 27 | 17 | 0.826608 | 0.855826 |
| 30 | 15 | 0.878221 | 0.906115 |
| 33 | 13 | 0.915306 | 0.946057 |
| 36 | 11 | 0.932853 | 0.971339 |
| 39 | 8 | 0.875653 | 0.927818 |
| 42 | 7 | 0.896588 | 0.955691 |
| 45 | 6 | 0.907528 | 0.974153 |
| 48 | 5 | 0.908051 | 0.982822 |
certified disjoint depth pairs (no common constant GF): 72 of 91; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 7 min
minimax |error| with one constant GF, 9–48 m: 12 min (GF in [0.649378, 0.655084))
minimax |error| with one constant GF, 12–48 m: 8 min (GF in [0.705904, 0.715076))
minimax |error| with one constant GF, 12–48 m: 8 min (GF in [0.705904, 0.715076))
minimax |error| with one constant GF, 12–33 m: 8 min (GF in [0.705904, 0.715076))

## IQ-1204 SF2 — convention: total (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 180 | 0.636141 | 0.637658 |
| 12 | 80 | 0.664167 | 0.669855 |
| 15 | 52 | 0.704021 | 0.712556 |
| 18 | 39 | 0.772291 | 0.783378 |
| 21 | 30 | 0.811356 | 0.823702 |
| 24 | 22 | 0.803723 | 0.825409 |
| 27 | 17 | 0.792183 | 0.813952 |
| 30 | 15 | 0.832609 | 0.860761 |
| 33 | 13 | 0.851519 | 0.887564 |
| 36 | 11 | 0.845113 | 0.890881 |
| 39 | 8 | 0.745859 | 0.808796 |
| 42 | 7 | 0.737032 | 0.809378 |
| 45 | 6 | 0.713375 | 0.796114 |
| 48 | 5 | 0.675455 | 0.768092 |
certified disjoint depth pairs (no common constant GF): 70 of 91; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 7 min
minimax |error| with one constant GF, 9–48 m: 11 min (GF in [0.649378, 0.653136))
minimax |error| with one constant GF, 12–48 m: 7 min (GF in [0.702800, 0.706922))
minimax |error| with one constant GF, 12–48 m: 7 min (GF in [0.702800, 0.706922))
minimax |error| with one constant GF, 12–33 m: 7 min (GF in [0.702800, 0.706922))

## DSAT — convention: dwell (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 283 | 0.752864 | 0.753807 |
| 12 | 144 | 0.900966 | 0.904132 |
| 15 | 85 | 0.960493 | 0.966862 |
| 18 | 59 | 0.979679 | 0.988416 |
| 21 | 41 | 0.975604 | 0.986985 |
| 24 | 32 | 1.005876 | 1.023818 |
| 27 | 25 | 1.020679 | 1.039428 |
| 30 | 20 | 1.029786 | 1.056648 |
| 33 | 17 | 1.052164 | 1.086267 |
| 36 | 14 | 1.042128 | 1.085065 |
| 39 | 11 | 1.019520 | 1.059744 |
| 42 | 9 | 1.009891 | 1.059590 |
| 45 | 8 | 1.035250 | 1.091274 |
| 48 | 7 | 1.051389 | 1.114263 |
| 51 | 6 | 1.057934 | 1.128221 |
| 54 | 6 | 1.132783 | 1.204588 |
| 57 | 5 | 1.127550 | 1.207298 |
certified disjoint depth pairs (no common constant GF): 99 of 136; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 6 min
minimax |error| with one constant GF, 9–57 m: 39 min (GF in [0.782025, 0.784719))
minimax |error| with one constant GF, 12–57 m: 6 min (GF in [0.922269, 0.922309))
minimax |error| with one constant GF, 12–48 m: 6 min (GF in [0.922269, 0.922309))
minimax |error| with one constant GF, 12–33 m: 6 min (GF in [0.922269, 0.922309))

## DSAT — convention: total (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 283 | 0.752388 | 0.753336 |
| 12 | 144 | 0.898832 | 0.902025 |
| 15 | 85 | 0.955096 | 0.961561 |
| 18 | 59 | 0.970714 | 0.979678 |
| 21 | 41 | 0.961774 | 0.973664 |
| 24 | 32 | 0.980881 | 0.999743 |
| 27 | 25 | 0.990531 | 1.010906 |
| 30 | 20 | 0.981566 | 1.011030 |
| 33 | 17 | 0.984511 | 1.022263 |
| 36 | 14 | 0.971340 | 1.006632 |
| 39 | 11 | 0.919435 | 0.967966 |
| 42 | 9 | 0.875721 | 0.936556 |
| 45 | 8 | 0.871987 | 0.941562 |
| 48 | 7 | 0.854480 | 0.933697 |
| 51 | 6 | 0.822290 | 0.912135 |
| 54 | 6 | 0.875966 | 0.969086 |
| 57 | 5 | 0.824195 | 0.929121 |
certified disjoint depth pairs (no common constant GF): 93 of 136; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 6 min
minimax |error| with one constant GF, 9–57 m: 38 min (GF in [0.783224, 0.783720))
minimax |error| with one constant GF, 12–57 m: 6 min (GF in [0.913738, 0.920357))
minimax |error| with one constant GF, 12–48 m: 6 min (GF in [0.913738, 0.920357))
minimax |error| with one constant GF, 12–33 m: 6 min (GF in [0.913738, 0.920357))

## Suunto RGBM P0 — convention: dwell (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 12 | 124 | 0.840028 | 0.842562 |
| 15 | 72 | 0.866284 | 0.874343 |
| 18 | 52 | 0.911811 | 0.922268 |
| 21 | 37 | 0.925560 | 0.938782 |
| 24 | 29 | 0.952498 | 0.967907 |
| 27 | 23 | 0.979911 | 1.000859 |
| 30 | 18 | 0.971376 | 1.001389 |
| 33 | 13 | 0.915306 | 0.946057 |
| 36 | 11 | 0.932853 | 0.971339 |
| 39 | 9 | 0.927819 | 0.975653 |
| 42 | 7 | 0.896588 | 0.955691 |
| 45 | 6 | 0.907528 | 0.974153 |
certified disjoint depth pairs (no common constant GF): 41 of 66; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 6 min
minimax |error| with one constant GF, 12–45 m: 6 min (GF in [0.852518, 0.856845))
minimax |error| with one constant GF, 12–45 m: 6 min (GF in [0.852518, 0.856845))
minimax |error| with one constant GF, 12–45 m: 6 min (GF in [0.852518, 0.856845))
minimax |error| with one constant GF, 12–33 m: 6 min (GF in [0.852518, 0.856845))

## Suunto RGBM P0 — convention: total (descent 18, ascent 9 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 12 | 124 | 0.838313 | 0.840877 |
| 15 | 72 | 0.859455 | 0.867636 |
| 18 | 52 | 0.901082 | 0.911810 |
| 21 | 37 | 0.909494 | 0.923307 |
| 24 | 29 | 0.933062 | 0.947772 |
| 27 | 23 | 0.946227 | 0.968992 |
| 30 | 18 | 0.917501 | 0.950421 |
| 33 | 13 | 0.851519 | 0.887564 |
| 36 | 11 | 0.845113 | 0.890881 |
| 39 | 9 | 0.808797 | 0.866510 |
| 42 | 7 | 0.737032 | 0.809378 |
| 45 | 6 | 0.713375 | 0.796114 |
certified disjoint depth pairs (no common constant GF): 52 of 66; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 5 min
minimax |error| with one constant GF, 12–45 m: 5 min (GF in [0.850383, 0.853032))
minimax |error| with one constant GF, 12–45 m: 5 min (GF in [0.850383, 0.853032))
minimax |error| with one constant GF, 12–45 m: 5 min (GF in [0.850383, 0.853032))
minimax |error| with one constant GF, 12–33 m: 5 min (GF in [0.850383, 0.853032))

## DSAT (18/18) — convention: dwell (descent 18, ascent 18 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 283 | 0.755438 | 0.756385 |
| 12 | 144 | 0.905595 | 0.908788 |
| 15 | 85 | 0.967853 | 0.974319 |
| 18 | 59 | 0.991630 | 1.000594 |
| 21 | 41 | 0.995342 | 1.007231 |
| 24 | 32 | 1.027105 | 1.043315 |
| 27 | 25 | 1.056057 | 1.076432 |
| 30 | 20 | 1.061730 | 1.091193 |
| 33 | 17 | 1.094033 | 1.119519 |
| 36 | 14 | 1.106654 | 1.141946 |
| 39 | 11 | 1.076032 | 1.124563 |
| 42 | 9 | 1.054816 | 1.115651 |
| 45 | 8 | 1.074736 | 1.144310 |
| 48 | 7 | 1.081979 | 1.161195 |
| 51 | 6 | 1.075577 | 1.165422 |
| 54 | 6 | 1.156027 | 1.249147 |
| 57 | 5 | 1.131962 | 1.236888 |
certified disjoint depth pairs (no common constant GF): 97 of 136; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 7 min
minimax |error| with one constant GF, 9–57 m: 40 min (GF in [0.784110, 0.788099))
minimax |error| with one constant GF, 12–57 m: 7 min (GF in [0.921997, 0.930042))
minimax |error| with one constant GF, 12–48 m: 7 min (GF in [0.921997, 0.930042))
minimax |error| with one constant GF, 12–33 m: 7 min (GF in [0.921997, 0.930042))

## DSAT (18/18) — convention: total (descent 18, ascent 18 m/min)
| depth m | n | lower: G(n) | upper: G(n+1) |
|---:|---:|---:|---:|
| 9 | 283 | 0.754960 | 0.755912 |
| 12 | 144 | 0.903443 | 0.906664 |
| 15 | 85 | 0.962374 | 0.968938 |
| 18 | 59 | 0.982432 | 0.991629 |
| 21 | 41 | 0.980894 | 0.993315 |
| 24 | 32 | 1.009385 | 1.022796 |
| 27 | 25 | 1.023294 | 1.045436 |
| 30 | 20 | 1.014347 | 1.041158 |
| 33 | 17 | 1.041163 | 1.071038 |
| 36 | 14 | 1.026196 | 1.068166 |
| 39 | 11 | 0.955279 | 1.013832 |
| 42 | 9 | 0.897497 | 0.965051 |
| 45 | 8 | 0.893704 | 0.959080 |
| 48 | 7 | 0.871036 | 0.950275 |
| 51 | 6 | 0.826598 | 0.922268 |
| 54 | 6 | 0.872120 | 0.972332 |
| 57 | 5 | 0.796389 | 0.916601 |
certified disjoint depth pairs (no common constant GF): 99 of 136; 12 m and 18 m disjoint: True
minimax |error| with one constant GF, 12 m and 18 m rows only: 6 min
minimax |error| with one constant GF, 9–57 m: 39 min (GF in [0.785346, 0.787104))
minimax |error| with one constant GF, 12–57 m: 6 min (GF in [0.921997, 0.925152))
minimax |error| with one constant GF, 12–48 m: 6 min (GF in [0.921997, 0.925152))
minimax |error| with one constant GF, 12–33 m: 6 min (GF in [0.921997, 0.925152))


---

# Sayer et al. (2014) Table 3 rescored — descent 18 m/min, ascent 9 m/min

| model | E15 | E20 | E30 | E40 | E50 | spread | one GF within ±1 min | smallest tolerance on a 0.25-min grid (min) | GF range at that tolerance |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| DCIEM (table) | 0.884 | 0.828 | 0.833 | 0.767 | 0.804 | 0.116 | no | 2.75 | 0.862–0.866 |
| Buhlmann/SAA (table) | 0.884 | 0.828 | 0.887 | 0.890 | 0.708 | 0.182 | no | 2.75 | 0.862–0.866 |
| UEMIS SDA | 0.843 | 0.803 | 0.853 | 0.969 | 1.027 | 0.224 | no | 2.5 | 0.831–0.840 |
| Apeks Quantum | 0.775 | 0.833 | 0.861 | 0.944 | 1.117 | 0.343 | no | 4.25 | 0.781–0.804 |
| Tusa DC Sapience | 0.769 |  |  | 0.944 | 1.117 | 0.348 | no | 4.25 | 0.781–0.799 |
| Tusa DC Hunter | 0.804 | 0.856 | 0.887 | 0.959 | 1.117 | 0.313 | no | 3.75 | 0.827–0.832 |
| Scubapro Xtender | 0.806 | 0.856 | 0.887 | 0.959 | 1.117 | 0.311 | no | 3.75 | 0.827–0.834 |
| Cressi Archimede 2 | 0.800 | 0.869 | 0.887 | 0.944 | 1.137 | 0.337 | no | 4.25 | 0.810–0.830 |
| Cressi Edy II | 0.802 | 0.869 | 0.887 | 0.959 | 1.137 | 0.334 | no | 4.25 | 0.810–0.834 |
| Apeks Pulse | 0.804 | 0.869 | 0.887 | 0.944 | 1.162 | 0.358 | no | 4.5 | 0.823–0.838 |
| Mares Nemo Excel | 0.806 | 0.856 | 0.894 | 1.007 | 1.117 | 0.311 | no | 3.75 | 0.827–0.834 |
| Oceanic Veo 250 | 0.804 | 0.828 | 0.950 | 1.016 | 1.097 | 0.293 | no | 4 | 0.833–0.834 |
| Mares Nemo | 0.815 | 0.860 | 0.894 | 1.007 | 1.117 | 0.302 | no | 3.75 | 0.827–0.846 |
| Mares Nemo Wide | 0.813 | 0.865 | 0.894 | 1.007 | 1.117 | 0.305 | no | 3.75 | 0.827–0.843 |
| Mares Puck wrist | 0.813 | 0.865 | 0.894 | 1.007 | 1.117 | 0.305 | no | 3.75 | 0.827–0.843 |
| Mares Puck Air | 0.809 | 0.860 | 0.907 | 1.007 | 1.117 | 0.309 | no | 3.75 | 0.827–0.838 |
| Mares Nemo Air | 0.815 | 0.863 | 0.894 | 1.007 | 1.117 | 0.302 | no | 3.75 | 0.827–0.846 |
| Mares Icon HD | 0.798 | 0.906 | 0.900 | 0.993 | 1.117 | 0.320 | no | 5.5 | 0.835–0.838 |
| Uwatec Smart Com | 0.811 | 0.869 | 0.894 | 1.025 | 1.162 | 0.351 | no | 4.5 | 0.823–0.847 |
| Uwatec Aladin Prime | 0.819 | 0.869 | 0.887 | 1.025 | 1.162 | 0.343 | no | 4.25 | 0.845–0.856 |
| Uwatec Aladin Tec 2 G | 0.819 | 0.869 | 0.894 | 1.025 | 1.162 | 0.343 | no | 4.25 | 0.845–0.856 |
| Uwatec Galileo Sol | 0.819 | 0.873 | 0.894 | 1.025 | 1.162 | 0.343 | no | 4.25 | 0.845–0.856 |
| Uwatec Galileo Terra | 0.819 | 0.873 | 0.894 | 1.025 | 1.162 | 0.343 | no | 4.25 | 0.845–0.856 |
| Uwatec Galileo Luna | 0.823 | 0.878 | 0.894 | 1.025 | 1.162 | 0.339 | no | 4.25 | 0.845–0.859 |
| Uwatec Smart Tec | 0.819 | 0.873 | 0.907 | 1.025 | 1.162 | 0.343 | no | 4.25 | 0.845–0.856 |
| Beuchat Voyager | 0.837 | 0.917 | 0.928 | 0.979 | 1.117 | 0.281 | no | 4 | 0.869–0.870 |
| Suunto Vyper Air | 0.845 | 0.903 | 0.960 | 0.993 | 1.117 | 0.272 | no | 3.25 | 0.872–0.872 |
| Suunto Spyder | 0.859 | 0.914 | 0.950 | 0.979 | 1.117 | 0.258 | no | 3.25 | 0.875–0.886 |
| Suunto Cobra 3 | 0.843 | 0.906 | 0.960 | 0.993 | 1.117 | 0.275 | no | 3.5 | 0.863–0.872 |
| Suunto Vyper | 0.843 | 0.906 | 0.960 | 0.993 | 1.117 | 0.275 | no | 3.5 | 0.863–0.872 |
| Suunto Cobra 2 | 0.837 | 0.906 | 0.972 | 0.993 | 1.117 | 0.281 | no | 3.75 | 0.859–0.868 |
| Suunto Vyper 2 | 0.845 | 0.906 | 0.972 | 0.993 | 1.117 | 0.272 | no | 3.5 | 0.866–0.874 |
| Suunto Stinger | 0.862 | 0.910 | 0.950 | 0.993 | 1.117 | 0.255 | no | 3.25 | 0.872–0.888 |
| Suunto Vytec DS black | 0.840 | 0.906 | 0.982 | 0.993 | 1.117 | 0.277 | no | 3.75 | 0.867–0.871 |
| Suunto D4 | 0.843 | 0.906 | 0.982 | 0.993 | 1.117 | 0.275 | no | 3.75 | 0.867–0.874 |
| Suunto Vytec silver | 0.843 | 0.906 | 0.982 | 0.993 | 1.117 | 0.275 | no | 3.75 | 0.867–0.874 |
| Suunto D9 | 0.845 | 0.906 | 0.982 | 0.993 | 1.117 | 0.272 | no | 3.5 | 0.874–0.874 |
| Suunto D6 | 0.845 | 0.906 | 0.982 | 0.993 | 1.117 | 0.272 | no | 3.5 | 0.874–0.874 |
| Uwatec Aladin One | 0.825 |  |  |  | 1.180 | 0.355 | no | 4.5 | 0.850–0.864 |
| Seemann XP 5 | 0.950 | 0.939 | 0.991 | 1.007 | 1.162 | 0.223 | no | 3 | 0.951–0.968 |
| Oceanic VT 3 | 0.937 | 0.962 | 1.025 | 0.993 | 1.180 | 0.243 | no | 3.25 | 0.955–0.959 |
| Oceanic Pro Plus 2 | 0.923 | 0.965 | 1.031 | 1.080 | 1.162 | 0.239 | no | 3.25 | 0.933–0.946 |
| Mares Nemo Sport | 0.804 | 0.873 | 0.950 | 1.136 | 1.441 | 0.637 | no | 8.75 | 0.854–0.874 |
| Oceanic Datamask HUD | 0.940 | 0.964 | 1.039 | 1.068 | 1.198 | 0.258 | no | 3.5 | 0.959–0.963 |
| Oceanic Atom 2 | 0.947 | 0.965 | 1.031 | 1.068 | 1.198 | 0.251 | no | 3.5 | 0.959–0.969 |

Computers: 43. Reproduced by one constant GF within ±1 min at all tested depths: 0; not: 43; undetermined: 0.
15 msw: equivalent GF across 43 computers 0.769–0.950 (median 0.819)
20 msw: equivalent GF across 41 computers 0.803–0.965 (median 0.873)
30 msw: equivalent GF across 41 computers 0.853–1.039 (median 0.907)
40 msw: equivalent GF across 42 computers 0.944–1.136 (median 0.993)
50 msw: equivalent GF across 43 computers 1.027–1.441 (median 1.117)


# Sayer et al. (2014) Table 3 rescored — descent instantaneous, ascent 9 m/min

| model | E15 | E20 | E30 | E40 | E50 | spread | one GF within ±1 min | smallest tolerance on a 0.25-min grid (min) | GF range at that tolerance |
|---|---:|---:|---:|---:|---:|---:|---|---:|---|
| DCIEM (table) | 0.887 | 0.836 | 0.857 | 0.839 | 0.928 | 0.092 | no | 2.5 | 0.867–0.870 |
| Buhlmann/SAA (table) | 0.887 | 0.836 | 0.912 | 0.951 | 0.842 | 0.114 | no | 2.5 | 0.867–0.870 |
| UEMIS SDA | 0.846 | 0.811 | 0.875 | 1.022 | 1.125 | 0.314 | no | 3.5 | 0.860–0.861 |
| Apeks Quantum | 0.778 | 0.840 | 0.883 | 0.999 | 1.205 | 0.427 | no | 5.5 | 0.797–0.815 |
| Tusa DC Sapience | 0.773 |  |  | 0.999 | 1.205 | 0.432 | no | 5.5 | 0.797–0.810 |
| Tusa DC Hunter | 0.807 | 0.864 | 0.912 | 1.013 | 1.205 | 0.398 | no | 5 | 0.842–0.846 |
| Scubapro Xtender | 0.809 | 0.864 | 0.912 | 1.013 | 1.205 | 0.396 | no | 5 | 0.842–0.849 |
| Cressi Archimede 2 | 0.802 | 0.876 | 0.912 | 0.999 | 1.222 | 0.419 | no | 5.5 | 0.824–0.844 |
| Cressi Edy II | 0.805 | 0.876 | 0.912 | 1.013 | 1.222 | 0.417 | no | 5.5 | 0.824–0.848 |
| Apeks Pulse | 0.807 | 0.876 | 0.912 | 0.999 | 1.244 | 0.437 | no | 5.75 | 0.838–0.853 |
| Mares Nemo Excel | 0.809 | 0.864 | 0.922 | 1.057 | 1.205 | 0.396 | no | 5 | 0.842–0.849 |
| Oceanic Veo 250 | 0.807 | 0.836 | 0.977 | 1.065 | 1.187 | 0.380 | no | 4.75 | 0.838–0.844 |
| Mares Nemo | 0.818 | 0.867 | 0.922 | 1.057 | 1.205 | 0.387 | no | 5 | 0.842–0.860 |
| Mares Nemo Wide | 0.815 | 0.873 | 0.922 | 1.057 | 1.205 | 0.389 | no | 5 | 0.842–0.857 |
| Mares Puck wrist | 0.815 | 0.873 | 0.922 | 1.057 | 1.205 | 0.389 | no | 5 | 0.842–0.857 |
| Mares Puck Air | 0.811 | 0.867 | 0.935 | 1.057 | 1.205 | 0.393 | no | 5 | 0.842–0.852 |
| Mares Nemo Air | 0.818 | 0.870 | 0.922 | 1.057 | 1.205 | 0.387 | no | 5 | 0.842–0.860 |
| Mares Icon HD | 0.800 | 0.912 | 0.929 | 1.044 | 1.205 | 0.404 | no | 5.75 | 0.840–0.844 |
| Uwatec Smart Com | 0.813 | 0.876 | 0.922 | 1.073 | 1.244 | 0.431 | no | 5.75 | 0.838–0.861 |
| Uwatec Aladin Prime | 0.823 | 0.876 | 0.912 | 1.073 | 1.244 | 0.421 | no | 5.5 | 0.860–0.869 |
| Uwatec Aladin Tec 2 G | 0.823 | 0.876 | 0.922 | 1.073 | 1.244 | 0.421 | no | 5.5 | 0.860–0.869 |
| Uwatec Galileo Sol | 0.823 | 0.880 | 0.922 | 1.073 | 1.244 | 0.421 | no | 5.5 | 0.860–0.869 |
| Uwatec Galileo Terra | 0.823 | 0.880 | 0.922 | 1.073 | 1.244 | 0.421 | no | 5.5 | 0.860–0.869 |
| Uwatec Galileo Luna | 0.826 | 0.885 | 0.922 | 1.073 | 1.244 | 0.418 | no | 5.5 | 0.860–0.873 |
| Uwatec Smart Tec | 0.823 | 0.880 | 0.935 | 1.073 | 1.244 | 0.421 | no | 5.5 | 0.860–0.869 |
| Beuchat Voyager | 0.840 | 0.924 | 0.955 | 1.031 | 1.205 | 0.364 | no | 4.75 | 0.867–0.879 |
| Suunto Vyper Air | 0.849 | 0.909 | 0.986 | 1.044 | 1.205 | 0.356 | no | 4.75 | 0.864–0.887 |
| Suunto Spyder | 0.863 | 0.920 | 0.977 | 1.031 | 1.205 | 0.342 | no | 4.5 | 0.886–0.898 |
| Suunto Cobra 3 | 0.846 | 0.912 | 0.986 | 1.044 | 1.205 | 0.358 | no | 4.75 | 0.864–0.885 |
| Suunto Vyper | 0.846 | 0.912 | 0.986 | 1.044 | 1.205 | 0.358 | no | 4.75 | 0.864–0.885 |
| Suunto Cobra 2 | 0.840 | 0.912 | 0.998 | 1.044 | 1.205 | 0.364 | no | 4.75 | 0.864–0.879 |
| Suunto Vyper 2 | 0.849 | 0.912 | 0.998 | 1.044 | 1.205 | 0.356 | no | 4.75 | 0.864–0.887 |
| Suunto Stinger | 0.865 | 0.916 | 0.977 | 1.044 | 1.205 | 0.339 | no | 4.5 | 0.886–0.901 |
| Suunto Vytec DS black | 0.844 | 0.912 | 1.006 | 1.044 | 1.205 | 0.361 | no | 4.75 | 0.864–0.883 |
| Suunto D4 | 0.846 | 0.912 | 1.006 | 1.044 | 1.205 | 0.358 | no | 4.75 | 0.864–0.885 |
| Suunto Vytec silver | 0.846 | 0.912 | 1.006 | 1.044 | 1.205 | 0.358 | no | 4.75 | 0.864–0.885 |
| Suunto D9 | 0.849 | 0.912 | 1.006 | 1.044 | 1.205 | 0.356 | no | 4.75 | 0.864–0.887 |
| Suunto D6 | 0.849 | 0.912 | 1.006 | 1.044 | 1.205 | 0.356 | no | 4.75 | 0.864–0.887 |
| Uwatec Aladin One | 0.829 |  |  |  | 1.260 | 0.431 | no | 5.75 | 0.864–0.877 |
| Seemann XP 5 | 0.953 | 0.945 | 1.015 | 1.057 | 1.244 | 0.299 | no | 4.25 | 0.964–0.980 |
| Oceanic VT 3 | 0.940 | 0.967 | 1.048 | 1.044 | 1.260 | 0.320 | no | 4.5 | 0.968–0.969 |
| Oceanic Pro Plus 2 | 0.926 | 0.971 | 1.053 | 1.127 | 1.244 | 0.318 | no | 4.5 | 0.944–0.957 |
| Mares Nemo Sport | 0.807 | 0.880 | 0.977 | 1.190 | 1.522 | 0.715 | no | 10 | 0.869–0.887 |
| Oceanic Datamask HUD | 0.943 | 0.969 | 1.061 | 1.112 | 1.276 | 0.333 | no | 4.75 | 0.972–0.973 |
| Oceanic Atom 2 | 0.949 | 0.971 | 1.053 | 1.112 | 1.276 | 0.327 | no | 4.75 | 0.972–0.979 |

Computers: 43. Reproduced by one constant GF within ±1 min at all tested depths: 0; not: 43; undetermined: 0.
15 msw: equivalent GF across 43 computers 0.773–0.953 (median 0.823)
20 msw: equivalent GF across 41 computers 0.811–0.971 (median 0.880)
30 msw: equivalent GF across 41 computers 0.875–1.061 (median 0.935)
40 msw: equivalent GF across 42 computers 0.999–1.190 (median 1.044)
50 msw: equivalent GF across 43 computers 1.125–1.522 (median 1.205)


Source: Sayer MDJ, Azzopardi E, Sieber A. Diving Hyperb Med 2014;44(4):193–201, Table 3 (mean maximum no-decompression dive durations, n = 1–3). Script: scripts/sayer_rescore.py.

---

## Chamber data: paired 15/50 m test, continuous tolerances and rate sensitivity

Generated by `scripts/sayer_summary.py` (certified verdicts; `sayer_summary.json`). Each model is scored separately. '15+50 m alone disjoint': E_50(t_50 − e) > E_15(t_15 + e) is certified, so no constant GF fits these two depths within e minutes. 'All depths no fit': the closed sets [E_d(t_d − e), E_d(t_d + e)] have certified empty intersection; window ends below the descent time are clipped to it. Continuous tolerance: bracket (width 10⁻⁶ min) of the smallest e admitting one GF; it measures the fit of one constant GF to published means, not measurement precision or replicate variability. The per-model tables above use a 0.25-min grid. Medians are over the models with data at that depth. Instantaneous descent: tissues at surface equilibrium on arrival at depth.

## primary (descent 18, ascent 9 m/min)
- E50 > 1: 43/43; E50 > E15: 43/43; increasing at every measured step: 39/43
- decreases: [['UEMIS SDA', 15, 20, '0.843', '0.803'], ['Mares Icon HD', 20, 30, '0.906', '0.900'], ['Seemann XP 5', 15, 20, '0.950', '0.939'], ['Oceanic VT 3', 30, 40, '1.025', '0.993']]
- ±1 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.09955302 (UEMIS SDA)
- ±2 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.00772851 (UEMIS SDA)
- ±2.25 min: 15+50 m alone disjoint 42/43; all depths no fit 43/43; smallest paired gap -0.01635920 (UEMIS SDA)
- ±2.5 min: 15+50 m alone disjoint 42/43; all depths no fit 42/43; smallest paired gap -0.04091997 (UEMIS SDA)
- continuous tolerance min/median/max: [[2.388305425643921, 2.388306140899658, 'UEMIS SDA'], [3.637932300567627, 3.6379330158233643, 'Suunto Vytec DS black'], [8.54427981376648, 8.544280529022217, 'Mares Nemo Sport']]; 0.25-min grid: [2.5, 3.75, 8.75]
- 15 msw: n 43, 0.7695 / 0.8190 / 0.9505, above 1: 0
- 20 msw: n 41, 0.8028 / 0.8732 / 0.9655, above 1: 0
- 30 msw: n 41, 0.8526 / 0.9073 / 1.0389, above 1: 4
- 40 msw: n 42, 0.9439 / 0.9933 / 1.1360, above 1: 19
- 50 msw: n 43, 1.0272 / 1.1174 / 1.4413, above 1: 43

## descent 16.7 (descent 167/10, ascent 9 m/min)
- E50 > 1: 43/43; E50 > E15: 43/43; increasing at every measured step: 39/43
- decreases: [['UEMIS SDA', 15, 20, '0.842', '0.802'], ['Mares Icon HD', 20, 30, '0.906', '0.898'], ['Seemann XP 5', 15, 20, '0.950', '0.938'], ['Oceanic VT 3', 30, 40, '1.023', '0.989']]
- ±1 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.09078108 (UEMIS SDA)
- ±2 min: 15+50 m alone disjoint 42/43; all depths no fit 43/43; smallest paired gap -0.00186702 (UEMIS SDA)
- ±2.25 min: 15+50 m alone disjoint 42/43; all depths no fit 43/43; smallest paired gap -0.02617194 (UEMIS SDA)
- ±2.5 min: 15+50 m alone disjoint 42/43; all depths no fit 42/43; smallest paired gap -0.05095464 (UEMIS SDA)
- 15 msw: n 43, 0.7692 / 0.8187 / 0.9503, above 1: 0
- 20 msw: n 41, 0.8021 / 0.8726 / 0.9651, above 1: 0
- 30 msw: n 41, 0.8507 / 0.9050 / 1.0371, above 1: 4
- 40 msw: n 42, 0.9393 / 0.9891 / 1.1316, above 1: 19
- 50 msw: n 43, 1.0189 / 1.1099 / 1.4347, above 1: 43

## descent 20 (descent 20, ascent 9 m/min)
- E50 > 1: 43/43; E50 > E15: 43/43; increasing at every measured step: 39/43
- decreases: [['UEMIS SDA', 15, 20, '0.843', '0.804'], ['Mares Icon HD', 20, 30, '0.907', '0.903'], ['Seemann XP 5', 15, 20, '0.951', '0.939'], ['Oceanic VT 3', 30, 40, '1.028', '0.999']]
- ±1 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.11065415 (UEMIS SDA)
- ±2 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.01987244 (UEMIS SDA)
- ±2.25 min: 15+50 m alone disjoint 42/43; all depths no fit 43/43; smallest paired gap -0.00394025 (UEMIS SDA)
- ±2.5 min: 15+50 m alone disjoint 42/43; all depths no fit 42/43; smallest paired gap -0.02822002 (UEMIS SDA)
- 15 msw: n 43, 0.7698 / 0.8193 / 0.9508, above 1: 0
- 20 msw: n 41, 0.8036 / 0.8739 / 0.9660, above 1: 0
- 30 msw: n 41, 0.8549 / 0.9102 / 1.0412, above 1: 4
- 40 msw: n 42, 0.9498 / 0.9987 / 1.1417, above 1: 19
- 50 msw: n 43, 1.0377 / 1.1267 / 1.4498, above 1: 43

## ascent 6 (descent 18, ascent 6 m/min)
- E50 > 1: 42/43; E50 > E15: 43/43; increasing at every measured step: 34/43
- decreases: [['UEMIS SDA', 15, 20, '0.837', '0.790'], ['Mares Icon HD', 20, 30, '0.889', '0.880'], ['Suunto Vytec DS black', 30, 40, '0.954', '0.953'], ['Suunto D4', 30, 40, '0.954', '0.953'], ['Suunto Vytec silver', 30, 40, '0.954', '0.953'], ['Suunto D9', 30, 40, '0.954', '0.953'], ['Suunto D6', 30, 40, '0.954', '0.953'], ['Seemann XP 5', 15, 20, '0.943', '0.920'], ['Oceanic VT 3', 30, 40, '0.994', '0.953']]
- ±1 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.09285388 (UEMIS SDA)
- ±2 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.01901356 (UEMIS SDA)
- ±2.25 min: 15+50 m alone disjoint 42/43; all depths no fit 43/43; smallest paired gap -0.00033139 (UEMIS SDA)
- ±2.5 min: 15+50 m alone disjoint 42/43; all depths no fit 43/43; smallest paired gap -0.02004636 (UEMIS SDA)
- 15 msw: n 43, 0.7612 / 0.8138 / 0.9433, above 1: 0
- 20 msw: n 41, 0.7899 / 0.8574 / 0.9536, above 1: 0
- 30 msw: n 41, 0.8202 / 0.8866 / 1.0066, above 1: 1
- 40 msw: n 42, 0.9034 / 0.9528 / 1.1131, above 1: 4
- 50 msw: n 43, 0.9985 / 1.0898 / 1.4055, above 1: 42

## ascent 12 (descent 18, ascent 12 m/min)
- E50 > 1: 43/43; E50 > E15: 43/43; increasing at every measured step: 40/43
- decreases: [['UEMIS SDA', 15, 20, '0.845', '0.814'], ['Seemann XP 5', 15, 20, '0.954', '0.948'], ['Oceanic VT 3', 30, 40, '1.041', '1.018']]
- ±1 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.09627671 (UEMIS SDA)
- ±2 min: 15+50 m alone disjoint 42/43; all depths no fit 43/43; smallest paired gap -0.00628780 (UEMIS SDA)
- ±2.25 min: 15+50 m alone disjoint 42/43; all depths no fit 43/43; smallest paired gap -0.03123251 (UEMIS SDA)
- ±2.5 min: 15+50 m alone disjoint 42/43; all depths no fit 42/43; smallest paired gap -0.05317165 (UEMIS SDA)
- 15 msw: n 43, 0.7736 / 0.8236 / 0.9541, above 1: 0
- 20 msw: n 41, 0.8145 / 0.8811 / 0.9754, above 1: 0
- 30 msw: n 41, 0.8758 / 0.9304 / 1.0553, above 1: 5
- 40 msw: n 42, 0.9631 / 1.0175 / 1.1671, above 1: 34
- 50 msw: n 43, 1.0366 / 1.1382 / 1.4572, above 1: 43

## instantaneous descent (descent instantaneous, ascent 9 m/min)
- E50 > 1: 43/43; E50 > E15: 43/43; increasing at every measured step: 40/43
- decreases: [['UEMIS SDA', 15, 20, '0.846', '0.811'], ['Seemann XP 5', 15, 20, '0.953', '0.945'], ['Oceanic VT 3', 30, 40, '1.048', '1.044']]
- ±1 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.20262164 (UEMIS SDA)
- ±2 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.12050454 (UEMIS SDA)
- ±2.25 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.09897694 (UEMIS SDA)
- ±2.5 min: 15+50 m alone disjoint 43/43; all depths no fit 43/43; smallest paired gap +0.07703192 (UEMIS SDA)
- continuous tolerance min/median/max: [[3.4901211261749268, 3.490121841430664, 'UEMIS SDA'], [4.811742782592773, 4.811743497848511, 'Mares Nemo Air'], [9.806849956512451, 9.806850671768188, 'Mares Nemo Sport']]; 0.25-min grid: [3.5, 5.0, 10.0]
- 15 msw: n 43, 0.7726 / 0.8227 / 0.9532, above 1: 0
- 20 msw: n 41, 0.8113 / 0.8802 / 0.9713, above 1: 0
- 30 msw: n 41, 0.8751 / 0.9355 / 1.0611, above 1: 10
- 40 msw: n 42, 0.9994 / 1.0442 / 1.1905, above 1: 38
- 50 msw: n 43, 1.1250 / 1.2047 / 1.5222, above 1: 43

UEMIS SDA, 50 msw (published mean 8.7 min, descent 18 m/min):
- ascent 9 m/min: E at the mean in [1.027239947, 1.027239948]; E = 1 at t in [8.33420773, 8.33420775] min
- ascent 6 m/min: E at the mean in [0.998486946, 0.998486947]; E = 1 at t in [8.72629066, 8.72629068] min
Manual NDL vs chamber mean (chamber minus manual, min): if the manual counts from leaving the surface; if it counts time at depth (18 m/min descent added):
- Suunto D9 15 m: manual 72, chamber 70.3, -1.70, -2.53
- Suunto D9 30 m: manual 18, chamber 20.0, +2.00, +0.33
- Suunto Cobra 2 15 m: manual 72, chamber 69.3, -2.70, -3.53
- Suunto Cobra 2 30 m: manual 18, chamber 19.7, +1.70, +0.03

The Suunto P0/A0 table lists 72 min at 15 m and 18 min at 30 m (D9, Suunto Oy 11/2005, Table 9.1; current English edition Table 10.1; Cobra 2, Table 9.1). The chamber means are those of Sayer et al. The two readings of the manual's clock differ by the 18 m/min descent time (0.83 min at 15 m, 1.67 min at 30 m). A difference such as +0.03 min is arithmetic on printed means, not a measurement resolution.

## Chamber data: continuous ranges of descent and ascent rate

Generated by `scripts/sayer_rate_ranges.py` (`sayer_rate_ranges.json`). At each depth independently, descent at any constant rate in [16.7, 20] m/min and direct ascent at any constant rate in [6, 12] m/min. Bottom tissue states at 16.7 and 20 m/min bound all others componentwise (depth is pointwise non-decreasing in the descent rate for a fixed dive duration); the ascent duration range is split into 128 closed pieces on which Schreiner's solution is enclosed through its monotone factors. A model is excluded when the certified lower bound of E at the deeper depth (t − e) exceeds the certified upper bound at the shallower depth (t + e) over all rate choices. This is a statement about the published means and the reference model, not about the rates actually used.

Descent 16.7–20 m/min and direct ascent 6–12 m/min, chosen independently per depth (constant within each move).

- ±1 min: 15 and 50 msw alone exclude one constant GF for 43/43 models (smallest certified gap > 0.074715660).
- ±2 min: 15 and 50 msw alone exclude one constant GF for 42/43 models (smallest certified gap > 0.022563079).
  - UEMIS SDA: excluded by 20 and 50 msw (gap > 0.001456544).

## Chamber data: target depth within ±0.1 m

Generated by `scripts/sayer_depth_range.py` (`sayer_depth_range.json`) and `scripts/uemis_depth_witness.py`. Sayer et al. report minor manual depth adjustments of about ±0.1 msw after compression. As a sensitivity analysis of a constant target depth (not a reconstruction of the chamber pressure history, and with surface pressure fixed at 1.0 bar), each tested depth d is replaced by any constant target depth in [d − 0.1, d + 0.1] m, chosen independently per depth, together with the rate ranges above. Bottom tissue states are componentwise non-decreasing in target depth and descent rate; the bottom required GF is bounded with the ambient pressure at the opposite end of each depth piece; the ascent is enclosed on 8 depth pieces × 128 duration pieces. The ±1 min result is unchanged; at ±2 min no pair of depths excludes UEMIS SDA within these bounds, and a witness shows that one constant GF fits all five of its means.

Constant target depth within ±0.1 m of each tested depth, descent 16.7–20 and direct ascent 6–12 m/min, chosen independently per depth.

- ±1 min: 15 and 50 msw alone exclude one constant GF for 43/43 models (smallest certified gap > 0.061233284).
- ±2 min: 15 and 50 msw alone exclude one constant GF for 42/43 models (smallest certified gap > 0.008261952).
  - UEMIS SDA: no pair of depths excludes one GF (bounds of this test).

Witness for UEMIS SDA (certified GF of descent, stay and direct ascent at mean − 2 and mean + 2 min):

| nominal msw | target depth (m) | descent | ascent | mean (min) | GF at mean - 2 | GF at mean + 2 | contains 0.844 |
|---:|---:|---:|---:|---:|---|---|---|
| 15 | 15 | 18 | 9 | 70 | ≤ 0.82520501 | ≥ 0.85945489 | yes |
| 20 | 20.1 | 20 | 12 | 33.3 | ≤ 0.79787301 | ≥ 0.84575668 | yes |
| 30 | 30 | 18 | 9 | 15.7 | ≤ 0.79216634 | ≥ 0.90726332 | yes |
| 40 | 40 | 16.7 | 6 | 11.5 | ≤ 0.83084492 | ≥ 1.02499292 | yes |
| 50 | 49.9 | 16.7 | 12 | 8.7 | ≤ 0.84313838 | ≥ 1.17820347 | yes |

All five windows contain GF 0.844: True. Common range contains [0.84313838, 0.84575668].

## Control: NDLs of a known algorithm (DecoTengu 0.14.1)

Generated by `scripts/known_gf_control.py`. NDLs from DecoTengu's public API with an empty decompression table as the criterion (air, 18 and 9 m/min, DecoTengu's own pressure map), scored on the reference scale with times counted from leaving the surface; the GF sets are also given with only the surface pressure and depth conversion changed to DecoTengu's. The statement that NDLs carry no information on GF_low applies to algorithms that, like DecoTengu, decide no-stop status at surfacing with GF_high.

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
