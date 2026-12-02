# Reference planner — reconstruction outputs, executed originals, one-factor swaps and external schedules 


Reference: ZHL-16C 1b, N2 0.79, vapour 0.0627 bar, surface 1.0 bar, 10 m = 1 bar, surface equilibrium.
stop = stop minutes; TTS = ascent time incl. stops; anchor = depth at and below which the generator applied GF_low
(GF linear in depth to GF_high at the surface); first stop = first depth with a positive stop;
g* = certified GF (finite maximum, 40-digit enclosure, rounded to nearest); witness = (depth, compartment);
Hmin = least GF_high complying at the nominal GF_low with the generator's anchor; active = endpoint(s) attaining Hmin;
pair = verdict for the nominal (GF_low, GF_high) at every instant (comply / violate / undetermined);
rate = rate condition met on every piece whose GF varies (Lean wplanSafe_iff_wplanEnd applies).

## nominal 30/70
| reconstruction | profile | stop min | TTS min | anchor m | first stop m | g* | witness | Hmin@L | active | pair | rate |
|---|---|---:|---:|---:|---:|---:|---|---:|---|---|---|
| Baker-type (C-1b) | 30m/25 | 19.0 | 22.0 | 15 | 9 | 0.688005 | 0 m c6 | 0.688005 | 0 m c6 | comply | yes |
| Baker-type (C-1b) | 40m/20 | 34.0 | 38.0 | 18 | 15 | 0.697478 | 0 m c6 | 0.697478 | 0 m c6 | comply | yes |
| Baker-type (C-1b) | 45m/30 | 96.0 | 100.5 | 24 | 21 | 0.697904 | 0 m c8 | 0.697904 | 0 m c8 | comply | yes |
| Baker-type (C-1b) | 50m/25 | 95.0 | 100.0 | 27 | 21 | 0.695159 | 0 m c8 | 0.696448 | 3 m c6 | comply | yes |
| Baker-type (C-1b) | multilevel 30/40→21/15 | 70.0 | 73.0 | 12 | 12 | 0.696919 | 0 m c8 | 0.696919 | 0 m c8 | comply | yes |
| Subsurface | 30m/25 | 21.0 | 24.3 | 12.04 | 12 | 0.686637 | 0 m c6 | 0.686637 | 0 m c6 | comply | yes |
| Subsurface | 40m/20 | 35.0 | 39.4 | 17.31 | 15 | 0.690582 | 0 m c6 | 0.691967 | 3 m c4 | comply | yes |
| Subsurface | 45m/30 | 100.0 | 105.0 | 22.38 | 21 | 0.689155 | 0 m c8 | 0.692937 | 3 m c7 | comply | yes |
| Subsurface | 50m/25 | 98.0 | 103.6 | 24.35 | 24 | 0.694023 | 0 m c8 | 0.694023 | 0 m c8 | comply | yes |
| Subsurface | multilevel 30/40→21/15 | 73.0 | 76.3 | 11.14 | 12 | 0.690511 | 0 m c8 | 0.690511 | 0 m c8 | comply | yes |
| OSTC4 | 30m/25 | 18.7 | 21.7 | 15 | 9 | 0.689958 | 0 m c6 | 0.693234 | 3 m c4 | comply | yes |
| OSTC4 | 40m/20 | 34.0 | 38.0 | 18 | 15 | 0.690342 | 0 m c6 | 0.692095 | 6 m c3 | comply | yes |
| OSTC4 | 45m/30 | 97.7 | 102.2 | 24 | 21 | 0.686595 | 0 m c8 | 0.690687 | 9 m c4 | comply | yes |
| OSTC4 | 50m/25 | 95.2 | 100.2 | 27 | 21 | 0.686340 | 0 m c8 | 0.691270 | 6 m c5 | comply | yes |
| OSTC4 | multilevel 30/40→21/15 | 71.8 | 74.8 | 12 | 12 | 0.686997 | 0 m c8 | 0.688267 | 3 m c6 | comply | yes |
| hwOS | 30m/25 | 17.0 | 20.0 | 12 | 12 | 0.723844 | 0 m c6 | 0.726304 | 3 m c4 | violate | yes |
| hwOS | 40m/20 | 31.0 | 35.0 | 18 | 15 | 0.725977 | 0 m c6 | 0.725977 | 0 m c6 | violate | yes |
| hwOS | 45m/30 | 90.0 | 94.5 | 24 | 21 | 0.729218 | 0 m c8 | 0.729218 | 0 m c8 | violate | yes |
| hwOS | 50m/25 | 88.0 | 93.0 | 27 | 21 | 0.728870 | 0 m c8 | 0.728870 | 0 m c8 | violate | yes |
| hwOS | multilevel 30/40→21/15 | 64.0 | 67.0 | 12 | 12 | 0.727178 | 0 m c8 | 0.751793 | 9 m c4 | violate | yes |
| DecoTengu(16C) | 30m/25 | 19.0 | 22.0 | 12 | 12 | 0.701926 | 0 m c6 | 0.706493 | 6 m c3 | violate | yes |
| DecoTengu(16C) | 40m/20 | 33.0 | 37.0 | 18 | 15 | 0.698975 | 0 m c6 | 0.705070 | 9 m c3 | violate | yes |
| DecoTengu(16C) | 45m/30 | 95.0 | 99.5 | 24 | 21 | 0.704610 | 0 m c8 | 0.704610 | 0 m c8 | violate | yes |
| DecoTengu(16C) | 50m/25 | 92.0 | 97.0 | 27 | 21 | 0.708378 | 0 m c8 | 0.708378 | 0 m c8 | violate | yes |
| DecoTengu(16C) | multilevel 30/40→21/15 | 69.0 | 72.0 | 12 | 12 | 0.703616 | 0 m c8 | 0.703616 | 0 m c8 | violate | yes |
| dive-deco | 30m/25 | 30.8 | 33.8 | 11.98 | 12 | 0.605844 | 0 m c6 | 0.605844 | 0 m c6 | comply | yes |
| dive-deco | 40m/20 | 43.4 | 47.4 | 16.56 | 18 | 0.632689 | 0 m c6 | 0.632689 | 0 m c6 | comply | yes |
| dive-deco | 45m/30 | 111.4 | 115.9 | 22.32 | 24 | 0.653357 | 0 m c8 | 0.653357 | 0 m c8 | comply | yes |
| dive-deco | 50m/25 | 108.4 | 113.4 | 24.28 | 24 | 0.657275 | 0 m c8 | 0.657275 | 0 m c8 | comply | yes |
| dive-deco | multilevel 30/40→21/15 | 97.2 | 100.2 | 11.08 | 12 | 0.598400 | 0 m c8 | 0.598400 | 0 m c8 | comply | yes |

g* > GF_high: 9/30; pair (GF_low, GF_high) violated with the generator's anchor: 10/30; undetermined: 0.

## nominal 40/85
| reconstruction | profile | stop min | TTS min | anchor m | first stop m | g* | witness | Hmin@L | active | pair | rate |
|---|---|---:|---:|---:|---:|---:|---|---:|---|---|---|
| Baker-type (C-1b) | 30m/25 | 9.0 | 12.0 | 12 | 6 | 0.840855 | 0 m c5 | 0.840855 | 0 m c5 | comply | yes |
| Baker-type (C-1b) | 40m/20 | 20.0 | 24.0 | 15 | 12 | 0.843987 | 0 m c6 | 0.849550 | 6 m c3 | comply | yes |
| Baker-type (C-1b) | 45m/30 | 66.0 | 70.5 | 21 | 18 | 0.841364 | 0 m c7 | 0.842585 | 6 m c5 | comply | yes |
| Baker-type (C-1b) | 50m/25 | 64.0 | 69.0 | 24 | 18 | 0.843517 | 0 m c7 | 0.843517 | 0 m c7 | comply | yes |
| Baker-type (C-1b) | multilevel 30/40→21/15 | 45.0 | 48.0 | 12 | 9 | 0.845901 | 0 m c7 | 0.845901 | 0 m c7 | comply | yes |
| Subsurface | 30m/25 | 10.0 | 13.3 | 10.26 | 9 | 0.830301 | 0 m c5 | 0.830301 | 0 m c5 | comply | yes |
| Subsurface | 40m/20 | 21.0 | 25.4 | 14.78 | 12 | 0.841667 | 0 m c6 | 0.841667 | 0 m c6 | comply | yes |
| Subsurface | 45m/30 | 67.0 | 72.0 | 20.14 | 18 | 0.841241 | 0 m c8 | 0.841241 | 0 m c8 | comply | yes |
| Subsurface | 50m/25 | 66.0 | 71.6 | 22.02 | 21 | 0.840282 | 0 m c7 | 0.843959 | 3 m c6 | comply | yes |
| Subsurface | multilevel 30/40→21/15 | 47.0 | 50.3 | 9.93 | 12 | 0.839751 | 0 m c7 | 0.840061 | 6 m c5 | comply | yes |
| OSTC4 | 30m/25 | 8.8 | 11.8 | 12 | 6 | 0.842558 | 0 m c5 | 0.842558 | 0 m c5 | comply | yes |
| OSTC4 | 40m/20 | 20.0 | 24.0 | 15 | 12 | 0.839504 | 0 m c6 | 0.839504 | 0 m c6 | comply | yes |
| OSTC4 | 45m/30 | 65.8 | 70.3 | 21 | 18 | 0.839337 | 0 m c7 | 0.841761 | 6 m c5 | comply | yes |
| OSTC4 | 50m/25 | 64.2 | 69.2 | 24 | 18 | 0.838516 | 0 m c7 | 0.840115 | 3 m c6 | comply | yes |
| OSTC4 | multilevel 30/40→21/15 | 45.3 | 48.3 | 12 | 9 | 0.838824 | 0 m c7 | 0.838824 | 0 m c7 | comply | yes |
| hwOS | 30m/25 | 8.0 | 11.0 | 12 | 6 | 0.863437 | 0 m c5 | 0.863437 | 0 m c5 | violate | yes |
| hwOS | 40m/20 | 18.0 | 22.0 | 15 | 12 | 0.866617 | 0 m c6 | 0.869951 | 3 m c4 | violate | yes |
| hwOS | 45m/30 | 62.0 | 66.5 | 21 | 18 | 0.877490 | 0 m c7 | 0.877490 | 0 m c7 | violate | yes |
| hwOS | 50m/25 | 60.0 | 65.0 | 24 | 18 | 0.879589 | 0 m c7 | 0.879589 | 0 m c7 | violate | yes |
| hwOS | multilevel 30/40→21/15 | 41.0 | 44.0 | 12 | 9 | 0.881486 | 0 m c7 | 0.881486 | 0 m c7 | violate | yes |
| DecoTengu(16C) | 30m/25 | 9.0 | 12.0 | 12 | 6 | 0.840855 | 0 m c5 | 0.840855 | 0 m c5 | comply | yes |
| DecoTengu(16C) | 40m/20 | 20.0 | 24.0 | 15 | 12 | 0.843987 | 0 m c6 | 0.849550 | 6 m c3 | comply | yes |
| DecoTengu(16C) | 45m/30 | 65.0 | 69.5 | 21 | 18 | 0.849227 | 0 m c7 | 0.855648 | 3 m c6 | violate | yes |
| DecoTengu(16C) | 50m/25 | 63.0 | 68.0 | 24 | 18 | 0.848528 | 0 m c7 | 0.854363 | 6 m c5 | violate | yes |
| DecoTengu(16C) | multilevel 30/40→21/15 | 44.0 | 47.0 | 12 | 9 | 0.850534 | 0 m c7 | 0.856040 | 6 m c5 | violate | yes |
| dive-deco | 30m/25 | 17.9 | 20.9 | 10.18 | 12 | 0.723709 | 0 m c6 | 0.723709 | 0 m c6 | comply | yes |
| dive-deco | 40m/20 | 28.5 | 32.5 | 14.56 | 15 | 0.762594 | 0 m c6 | 0.762594 | 0 m c6 | comply | yes |
| dive-deco | 45m/30 | 78.1 | 82.6 | 20.06 | 21 | 0.789975 | 0 m c8 | 0.789975 | 0 m c8 | comply | yes |
| dive-deco | 50m/25 | 74.3 | 79.3 | 21.94 | 21 | 0.796071 | 0 m c8 | 0.796071 | 0 m c8 | comply | yes |
| dive-deco | multilevel 30/40→21/15 | 68.5 | 71.5 | 9.87 | 12 | 0.720193 | 0 m c8 | 0.720193 | 0 m c8 | comply | yes |

g* > GF_high: 6/30; pair (GF_low, GF_high) violated with the generator's anchor: 8/30; undetermined: 0.

## nominal 50/80
| reconstruction | profile | stop min | TTS min | anchor m | first stop m | g* | witness | Hmin@L | active | pair | rate |
|---|---|---:|---:|---:|---:|---:|---|---:|---|---|---|
| Baker-type (C-1b) | 30m/25 | 12.0 | 15.0 | 9 | 9 | 0.787391 | 0 m c5 | 0.787391 | 0 m c5 | comply | yes |
| Baker-type (C-1b) | 40m/20 | 23.0 | 27.0 | 15 | 12 | 0.798307 | 0 m c6 | 0.798307 | 0 m c6 | comply | yes |
| Baker-type (C-1b) | 45m/30 | 71.0 | 75.5 | 21 | 18 | 0.794672 | 0 m c8 | 0.796946 | 9 m c4 | comply | yes |
| Baker-type (C-1b) | 50m/25 | 70.0 | 75.0 | 21 | 18 | 0.790156 | 0 m c8 | 0.797549 | 3 m c6 | comply | yes |
| Baker-type (C-1b) | multilevel 30/40→21/15 | 51.0 | 54.0 | 9 | 9 | 0.790350 | 0 m c7 | 0.796951 | 3 m c6 | comply | yes |
| Subsurface | 30m/25 | 12.0 | 15.3 | 9.9 | 6 | 0.782149 | 0 m c5 | 0.782149 | 0 m c5 | comply | yes |
| Subsurface | 40m/20 | 24.0 | 28.4 | 12.81 | 12 | 0.791358 | 0 m c6 | 0.791358 | 0 m c6 | comply | yes |
| Subsurface | 45m/30 | 73.0 | 78.0 | 18.08 | 18 | 0.791044 | 0 m c8 | 0.791559 | 12 m c3 | comply | yes |
| Subsurface | 50m/25 | 71.0 | 76.6 | 19.88 | 18 | 0.790868 | 0 m c8 | 0.790868 | 0 m c8 | comply | yes |
| Subsurface | multilevel 30/40→21/15 | 51.0 | 54.3 | 9.9 | 9 | 0.787664 | 0 m c7 | 0.787664 | 0 m c7 | comply | yes |
| OSTC4 | 30m/25 | 11.5 | 14.5 | 9 | 9 | 0.792441 | 0 m c5 | 0.792441 | 0 m c5 | comply | yes |
| OSTC4 | 40m/20 | 23.0 | 27.0 | 15 | 12 | 0.790792 | 0 m c6 | 0.793122 | 3 m c4 | comply | yes |
| OSTC4 | 45m/30 | 71.5 | 76.0 | 21 | 18 | 0.786221 | 0 m c8 | 0.789826 | 3 m c6 | comply | yes |
| OSTC4 | 50m/25 | 69.8 | 74.8 | 21 | 18 | 0.787008 | 0 m c7 | 0.789244 | 3 m c6 | comply | yes |
| OSTC4 | multilevel 30/40→21/15 | 51.3 | 54.3 | 9 | 9 | 0.788088 | 0 m c7 | 0.788088 | 0 m c7 | comply | yes |
| hwOS | 30m/25 | 10.0 | 13.0 | 9 | 6 | 0.818844 | 0 m c5 | 0.825482 | 3 m c3 | violate | yes |
| hwOS | 40m/20 | 21.0 | 25.0 | 15 | 12 | 0.823962 | 0 m c6 | 0.823962 | 0 m c6 | violate | yes |
| hwOS | 45m/30 | 67.0 | 71.5 | 18 | 18 | 0.825764 | 0 m c7 | 0.825764 | 0 m c7 | violate | yes |
| hwOS | 50m/25 | 66.0 | 71.0 | 21 | 18 | 0.821275 | 0 m c7 | 0.825632 | 3 m c6 | violate | yes |
| hwOS | multilevel 30/40→21/15 | 47.0 | 50.0 | 9 | 9 | 0.823599 | 0 m c7 | 0.835227 | 3 m c6 | violate | yes |
| DecoTengu(16C) | 30m/25 | 11.0 | 14.0 | 9 | 6 | 0.803224 | 0 m c5 | 0.811540 | 6 m c3 | violate | yes |
| DecoTengu(16C) | 40m/20 | 23.0 | 27.0 | 15 | 12 | 0.793477 | 0 m c6 | 0.805709 | 3 m c4 | violate | yes |
| DecoTengu(16C) | 45m/30 | 70.0 | 74.5 | 18 | 18 | 0.807152 | 0 m c8 | 0.812251 | 12 m c3 | violate | yes |
| DecoTengu(16C) | 50m/25 | 68.0 | 73.0 | 21 | 18 | 0.802910 | 0 m c7 | 0.806911 | 3 m c6 | violate | yes |
| DecoTengu(16C) | multilevel 30/40→21/15 | 50.0 | 53.0 | 9 | 9 | 0.801003 | 0 m c7 | 0.801003 | 0 m c7 | violate | yes |
| dive-deco | 30m/25 | 18.6 | 21.6 | 8.53 | 9 | 0.700935 | 0 m c6 | 0.700935 | 0 m c6 | comply | yes |
| dive-deco | 40m/20 | 29.1 | 33.1 | 12.73 | 12 | 0.735272 | 0 m c6 | 0.735272 | 0 m c6 | comply | yes |
| dive-deco | 45m/30 | 80.7 | 85.2 | 18 | 18 | 0.757385 | 0 m c8 | 0.757385 | 0 m c8 | comply | yes |
| dive-deco | 50m/25 | 77.1 | 82.1 | 19.8 | 21 | 0.761439 | 0 m c8 | 0.761439 | 0 m c8 | comply | yes |
| dive-deco | multilevel 30/40→21/15 | 67.0 | 70.0 | 8.71 | 9 | 0.703709 | 0 m c8 | 0.703709 | 0 m c8 | comply | yes |

g* > GF_high: 9/30; pair (GF_low, GF_high) violated with the generator's anchor: 10/30; undetermined: 0.

Anchor differs from the first positive stop in 76 of 90 plans. Self-verification against each reconstruction's own model: 90/90. Rate condition met on all sloped pieces: 90/90.

---

# native_runs.py output: original programs executed, rescored in the reference model

Reference: ZHL-16C 1b, N2 0.79, vapour 0.0627 bar, surface 1.0 bar, 10 m = 1 bar. Paths: descent 20 m/min, ascent 10 m/min.
anchor = the program's GF anchor (DecoTengu: first stop; Baker: Deco_Stop_Depth after the projected ascent).
recon = the corresponding parametric reconstruction (supplement/reference_planner/reconstructions.md). Hmin at the nominal GF_low with the program's anchor.

| program | setting | profile | stops (m/min) | stop min | anchor m | g* | Hmin@L | active | pair | recon stop min | recon anchor m | same stops |
|---|---|---|---|---:|---:|---:|---:|---|---|---:|---:|---|
| DecoTengu 0.14.1 ZH_L16B_GF (usage example) | 30/85 | 35m/38.25 | 18/1 15/1 12/4 9/6 6/10 3/22 | 44.00 | 18 | 0.931015 | 0.931015 | 0 m c7 | violate | - | - | - |
| DecoTengu 0.14.1 ZH_L16C_GF (usage example) | 30/85 | 35m/38.25 | 18/1 15/1 12/4 9/6 6/14 3/26 | 52.00 | 18 | 0.851092 | 0.851092 | 0 m c7 | violate | - | - | - |
| DecoTengu 0.14.1 ZH_L16C_GF | 30/70 | 30m/25 | 12/1 9/3 6/5 3/11 | 20.00 | 12 | 0.698292 | 0.698292 | 0 m c6 | comply | 19 | 12 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 30/70 | 30m/25 | 15/1 12/0.7 9/1.7 6/4.7 3/9.7 | 17.80 | 15 | 0.728081 | 0.728081 | 0 m c6 | violate | 19 | 15 | no |
| DecoTengu 0.14.1 ZH_L16C_GF | 30/70 | 40m/20 | 18/1 15/1 12/2 9/4 6/7 3/20 | 35.00 | 18 | 0.690906 | 0.695153 | 3 m c4 | comply | 33 | 18 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 30/70 | 40m/20 | 18/0.8 15/0.7 12/2.7 9/3.7 6/7.7 3/15.7 | 31.30 | 18 | 0.741721 | 0.741721 | 0 m c6 | violate | 34 | 18 | no |
| DecoTengu 0.14.1 ZH_L16C_GF | 30/70 | 45m/30 | 24/1 21/1 18/3 15/4 12/7 9/11 6/22 3/48 | 97.00 | 24 | 0.704927 | 0.704927 | 0 m c8 | violate | 95 | 24 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 30/70 | 45m/30 | 24/0.65 21/0.7 18/3.7 15/3.7 12/7.7 9/9.7 6/20.7 3/41.7 | 88.55 | 24 | 0.754779 | 0.754779 | 0 m c8 | violate | 96 | 24 | no |
| DecoTengu 0.14.1 ZH_L16C_GF | 30/70 | 50m/25 | 24/1 21/2 18/3 15/4 12/7 9/11 6/22 3/46 | 96.00 | 24 | 0.705092 | 0.705092 | 0 m c8 | violate | 92 | 27 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 30/70 | 50m/25 | 27/0.2 24/0.7 21/1.7 18/2.7 15/4.7 12/6.7 9/9.7 6/19.7 3/40.7 | 86.80 | 27 | 0.752184 | 0.752184 | 0 m c8 | violate | 95 | 27 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 30/70 | multilevel 30/40→21/15 | 12/3.7 9/7.7 6/17.7 3/31.7 | 60.80 | 12 | 0.755134 | 0.755134 | 0 m c8 | violate | 70 | 12 | no |
| DecoTengu 0.14.1 ZH_L16C_GF | 40/85 | 30m/25 | 12/1 9/1 6/2 3/6 | 10.00 | 12 | 0.841423 | 0.841423 | 0 m c5 | comply | 9 | 12 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 40/85 | 30m/25 | 12/0.7 9/0.7 6/2.7 3/5.7 | 9.80 | 12 | 0.841427 | 0.841427 | 0 m c5 | comply | 9 | 12 | no |
| DecoTengu 0.14.1 ZH_L16C_GF | 40/85 | 40m/20 | 15/1 12/1 9/3 6/5 3/11 | 21.00 | 15 | 0.841991 | 0.841991 | 0 m c6 | comply | 20 | 15 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 40/85 | 40m/20 | 15/0.5 12/1.7 9/2.7 6/4.7 3/8.7 | 18.30 | 15 | 0.881944 | 0.881944 | 0 m c6 | violate | 20 | 15 | no |
| DecoTengu 0.14.1 ZH_L16C_GF | 40/85 | 45m/30 | 21/1 18/1 15/3 12/6 9/8 6/16 3/31 | 66.00 | 21 | 0.848776 | 0.849364 | 3 m c6 | comply | 65 | 21 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 40/85 | 45m/30 | 21/0.35 18/1.7 15/3.7 12/4.7 9/6.7 6/14.7 3/27.7 | 59.55 | 21 | 0.906943 | 0.906943 | 0 m c7 | violate | 66 | 21 | no |
| DecoTengu 0.14.1 ZH_L16C_GF | 40/85 | 50m/25 | 21/1 18/3 15/3 12/5 9/8 6/16 3/30 | 66.00 | 21 | 0.850010 | 0.850010 | 0 m c7 | violate | 63 | 24 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 40/85 | 50m/25 | 24/0.9 21/0.7 18/1.7 15/2.7 12/5.7 9/6.7 6/13.7 3/26.7 | 58.80 | 24 | 0.914638 | 0.914638 | 0 m c7 | violate | 64 | 24 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 40/85 | multilevel 30/40→21/15 | 12/0.7 9/3.7 6/11.7 3/22.7 | 38.80 | 12 | 0.907719 | 0.907719 | 0 m c7 | violate | 45 | 12 | no |
| DecoTengu 0.14.1 ZH_L16C_GF | 50/80 | 30m/25 | 9/1 6/3 3/8 | 12.00 | 9 | 0.787391 | 0.787391 | 0 m c5 | comply | 11 | 9 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 50/80 | 30m/25 | 9/1.4 6/2.7 3/6.7 | 10.80 | 9 | 0.815675 | 0.815675 | 0 m c5 | violate | 12 | 9 | no |
| DecoTengu 0.14.1 ZH_L16C_GF | 50/80 | 40m/20 | 12/2 9/3 6/6 3/13 | 24.00 | 12 | 0.796585 | 0.796585 | 0 m c6 | comply | 23 | 15 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 50/80 | 40m/20 | 15/0.5 12/0.7 9/3.7 6/5.7 3/9.7 | 20.30 | 15 | 0.850169 | 0.850169 | 0 m c6 | violate | 23 | 15 | no |
| DecoTengu 0.14.1 ZH_L16C_GF | 50/80 | 45m/30 | 18/2 15/3 12/6 9/9 6/18 3/35 | 73.00 | 18 | 0.799468 | 0.799468 | 0 m c8 | comply | 70 | 18 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 50/80 | 45m/30 | 21/0.35 18/0.7 15/3.7 12/5.7 9/6.7 6/16.7 3/30.7 | 64.55 | 21 | 0.850650 | 0.850650 | 0 m c7 | violate | 71 | 21 | no |
| DecoTengu 0.14.1 ZH_L16C_GF | 50/80 | 50m/25 | 21/1 18/1 15/4 12/5 9/8 6/18 3/33 | 70.00 | 21 | 0.797570 | 0.797570 | 0 m c8 | comply | 68 | 21 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 50/80 | 50m/25 | 21/0.6 18/1.7 15/3.7 12/5.7 9/6.7 6/15.7 3/29.7 | 63.80 | 21 | 0.856023 | 0.856023 | 0 m c7 | violate | 70 | 21 | no |
| Baker gfdeco.f (ZH-L16B/GF) | 50/80 | multilevel 30/40→21/15 | 9/5.4 6/12.7 3/25.7 | 43.80 | 9 | 0.857480 | 0.858605 | 3 m c6 | violate | 51 | 9 | no |

DecoTengu 0.14.1 ZH_L16C_GF 30/70: plans 4; g* > H 2; pair violated 2; stop sequence equal to reconstruction 0; stop-total difference program − reconstruction: +1.00, +2.00, +2.00, +4.00
DecoTengu 0.14.1 ZH_L16C_GF 40/85: plans 4; g* > H 1; pair violated 1; stop sequence equal to reconstruction 0; stop-total difference program − reconstruction: +1.00, +1.00, +1.00, +3.00
DecoTengu 0.14.1 ZH_L16C_GF 50/80: plans 4; g* > H 0; pair violated 0; stop sequence equal to reconstruction 0; stop-total difference program − reconstruction: +1.00, +1.00, +3.00, +2.00
Baker gfdeco.f 30/70: plans 5; g* > H 5; pair violated 5; stop sequence equal to reconstruction 0; stop-total difference program − reconstruction: -1.20, -2.70, -7.45, -8.20, -9.20
Baker gfdeco.f 40/85: plans 5; g* > H 4; pair violated 4; stop sequence equal to reconstruction 0; stop-total difference program − reconstruction: +0.80, -1.70, -6.45, -5.20, -6.20
Baker gfdeco.f 50/80: plans 5; g* > H 5; pair violated 5; stop sequence equal to reconstruction 0; stop-total difference program − reconstruction: -1.20, -2.70, -6.45, -6.20, -7.20
DecoTengu verdict changes when the reconstruction's schedule is replaced by the official one: 7 — 30/70 30m/25: reconstruction violate -> official comply; 30/70 40m/20: reconstruction violate -> official comply; 40/85 45m/30: reconstruction violate -> official comply; 50/80 30m/25: reconstruction violate -> official comply; 50/80 40m/20: reconstruction violate -> official comply; 50/80 45m/30: reconstruction violate -> official comply; 50/80 50m/25: reconstruction violate -> official comply

---

# attribution.py output

Each row changes one parameter of the named parametric reconstruction; the original programs were not run.

| variant | g* range | stop 30/25 |
|---|---|---:|
| hwOS reconstruction | 0.863–0.881 | 8.0 |
| hwOS, depth conversion 0.1 bar/m (others fixed) | 0.841–0.851 | 9.0 |
| hwOS, compartment 1 = 5.0 min (others fixed) | 0.863–0.881 | 8.0 |
| hwOS, both swaps | 0.841–0.851 | 9.0 |
| dive-deco reconstruction (GF at segment start) | 0.720–0.796 | 17.9 |
| dive-deco, exact linear-GF check (others fixed) | 0.854–0.857 | 8.5 |
| dive-deco, GF of destination (others fixed) | 0.854–0.857 | 8.5 |
| dive-deco, compartment 1 = 5.0 min (others fixed) | 0.720–0.796 | 17.9 |
| dive-deco, anchor rounded up to 3 m grid (others fixed) | 0.743–0.801 | 15.4 |

---

# native_variants.py output: pressure maps, Baker one-factor comparison, raw gfdeco.f files

gfdeco.f SHA-256 5387bef0845efb1c204b4455f104ac351be0536bc09a2ed3a6781fb6babd3c73; one-factor variant gfdeco_C1b_a.f SHA-256 03507aae363afc1a20164ca84e49a9644219aa6fa40c7f625f496e30a86e34fd (nitrogen a-coefficients replaced by ZHL-16C 1b, msw; nothing else changed).
Compile: gfortran -std=legacy -o gfdeco gfdeco.f

## Baker gfdeco.f: original (ZH-L16B/GF) and a-coefficient switch to C-1b, scored in the reference model

| setting | profile | B: printed run times at stop ends (m:min) | B: physical waits (min) | B sum | B g* | B pair | C-a: physical waits sum | C-a g* | C-a Hmin@L | C-a pair |
|---|---|---|---|---:|---:|---|---:|---:|---:|---|
| 30/70 | 30m/25 | 15:29 12:30 9:32 6:37 3:47 | 1.00 0.70 1.70 4.70 9.70 | 17.80 | 0.728081 | violate | 20.80 | 0.687830 | 0.687830 | comply |
| 30/70 | 40m/20 | 18:25 15:26 12:29 9:33 6:41 3:57 | 0.80 0.70 2.70 3.70 7.70 15.70 | 31.30 | 0.741721 | violate | 35.30 | 0.687579 | 0.687579 | comply |
| 30/70 | 45m/30 | 24:35 21:36 18:40 15:44 12:52 9:62 6:83 3:125 | 0.65 0.70 3.70 3.70 7.70 9.70 20.70 41.70 | 88.55 | 0.754779 | violate | 100.55 | 0.687423 | 0.687423 | comply |
| 30/70 | 50m/25 | 27:30 24:31 21:33 18:36 15:41 12:48 9:58 6:78 3:119 | 0.20 0.70 1.70 2.70 4.70 6.70 9.70 19.70 40.70 | 86.80 | 0.752184 | violate | 98.80 | 0.685262 | 0.685262 | comply |
| 30/70 | multilevel 30/40→21/15 | 12:62 9:70 6:88 3:120 | 3.70 7.70 17.70 31.70 | 60.80 | 0.755134 | violate | 73.80 | 0.682656 | 0.682656 | comply |
| 40/85 | 30m/25 | 12:29 9:30 6:33 3:39 | 0.70 0.70 2.70 5.70 | 9.80 | 0.841427 | comply | 10.80 | 0.819402 | 0.819402 | comply |
| 40/85 | 40m/20 | 15:25 12:27 9:30 6:35 3:44 | 0.50 1.70 2.70 4.70 8.70 | 18.30 | 0.881944 | violate | 21.30 | 0.833562 | 0.833562 | comply |
| 40/85 | 45m/30 | 21:35 18:37 15:41 12:46 9:53 6:68 3:96 | 0.35 1.70 3.70 4.70 6.70 14.70 27.70 | 59.55 | 0.906943 | violate | 67.55 | 0.834263 | 0.834263 | comply |
| 40/85 | 50m/25 | 24:31 21:32 18:34 15:37 12:43 9:50 6:64 3:91 | 0.90 0.70 1.70 2.70 5.70 6.70 13.70 26.70 | 58.80 | 0.914638 | violate | 67.80 | 0.827101 | 0.827101 | comply |
| 40/85 | multilevel 30/40→21/15 | 12:59 9:63 6:75 3:98 | 0.70 3.70 11.70 22.70 | 38.80 | 0.907719 | violate | 46.80 | 0.832900 | 0.832900 | comply |
| 50/80 | 30m/25 | 9:30 6:33 3:40 | 1.40 2.70 6.70 | 10.80 | 0.815675 | violate | 12.80 | 0.773473 | 0.773473 | comply |
| 50/80 | 40m/20 | 15:25 12:26 9:30 6:36 3:46 | 0.50 0.70 3.70 5.70 9.70 | 20.30 | 0.850169 | violate | 25.30 | 0.773710 | 0.773710 | comply |
| 50/80 | 45m/30 | 21:35 18:36 15:40 12:46 9:53 6:70 3:101 | 0.35 0.70 3.70 5.70 6.70 16.70 30.70 | 64.55 | 0.850650 | violate | 74.55 | 0.782190 | 0.782190 | comply |
| 50/80 | 50m/25 | 21:31 18:33 15:37 12:43 9:50 6:66 3:96 | 0.60 1.70 3.70 5.70 6.70 15.70 29.70 | 63.80 | 0.856023 | violate | 72.80 | 0.784837 | 0.784837 | comply |
| 50/80 | multilevel 30/40→21/15 | 9:64 6:77 3:103 | 5.40 12.70 25.70 | 43.80 | 0.857480 | violate | 51.80 | 0.786860 | 0.786860 | comply |

Nominal pair violated in the reference model: B coefficients 14/15; C-1b a-coefficients 0/15.

## DecoTengu 0.14.1: verdict of the nominal pair under four pressure maps (12 conditions)

Margin = largest (required GF − scheduled GF) at segment endpoints; interior checked where the rate condition fails.

| surface bar | bar/m | reconstruction violations | official violations | verdicts that differ |
|---:|---:|---:|---:|---:|
| 1 | 0.1 | 10 | 3 | 7 |
| 1 | 0.09985 | 10 | 2 | 8 |
| 1.01325 | 0.1 | 2 | 0 | 2 |
| 1.01325 | 0.09985 | 0 | 0 | 0 |

| map | setting | profile | reconstruction | official | official margin |
|---|---|---|---|---|---:|
| 1/0.1 | 30/70 | 30m/25 | violate | comply | -0.001708105 |
| 1/0.1 | 30/70 | 40m/20 | violate | comply | -0.004039192 |
| 1/0.1 | 30/70 | 45m/30 | violate | violate | 0.004926875 |
| 1/0.1 | 30/70 | 50m/25 | violate | violate | 0.005092015 |
| 1/0.1 | 40/85 | 30m/25 | comply | comply | -0.008576581 |
| 1/0.1 | 40/85 | 40m/20 | comply | comply | -0.008009011 |
| 1/0.1 | 40/85 | 45m/30 | violate | comply | -0.000545348 |
| 1/0.1 | 40/85 | 50m/25 | violate | violate | 0.000010295 |
| 1/0.1 | 50/80 | 30m/25 | violate | comply | -0.012609332 |
| 1/0.1 | 50/80 | 40m/20 | violate | comply | -0.003415205 |
| 1/0.1 | 50/80 | 45m/30 | violate | comply | -0.000531785 |
| 1/0.1 | 50/80 | 50m/25 | violate | comply | -0.002430316 |
| 1/0.09985 | 30/70 | 30m/25 | violate | comply | -0.003319764 |
| 1/0.09985 | 30/70 | 40m/20 | violate | comply | -0.005261191 |
| 1/0.09985 | 30/70 | 45m/30 | violate | violate | 0.003124178 |
| 1/0.09985 | 30/70 | 50m/25 | violate | violate | 0.003289070 |
| 1/0.09985 | 40/85 | 30m/25 | comply | comply | -0.010296383 |
| 1/0.09985 | 40/85 | 40m/20 | comply | comply | -0.009836218 |
| 1/0.09985 | 40/85 | 45m/30 | violate | comply | -0.002157376 |
| 1/0.09985 | 40/85 | 50m/25 | violate | comply | -0.001923043 |
| 1/0.09985 | 50/80 | 30m/25 | violate | comply | -0.014248085 |
| 1/0.09985 | 50/80 | 40m/20 | violate | comply | -0.005174303 |
| 1/0.09985 | 50/80 | 45m/30 | violate | comply | -0.002476294 |
| 1/0.09985 | 50/80 | 50m/25 | violate | comply | -0.004322275 |
| 1.01325/0.1 | 30/70 | 30m/25 | comply | comply | -0.008207542 |
| 1.01325/0.1 | 30/70 | 40m/20 | comply | comply | -0.008587908 |
| 1.01325/0.1 | 30/70 | 45m/30 | comply | comply | -0.002564485 |
| 1.01325/0.1 | 30/70 | 50m/25 | violate | comply | -0.002399856 |
| 1.01325/0.1 | 40/85 | 30m/25 | comply | comply | -0.014847861 |
| 1.01325/0.1 | 40/85 | 40m/20 | comply | comply | -0.015019008 |
| 1.01325/0.1 | 40/85 | 45m/30 | comply | comply | -0.006846557 |
| 1.01325/0.1 | 40/85 | 50m/25 | comply | comply | -0.007533145 |
| 1.01325/0.1 | 50/80 | 30m/25 | comply | comply | -0.018687204 |
| 1.01325/0.1 | 50/80 | 40m/20 | comply | comply | -0.010263875 |
| 1.01325/0.1 | 50/80 | 45m/30 | violate | comply | -0.008315622 |
| 1.01325/0.1 | 50/80 | 50m/25 | comply | comply | -0.009834899 |
| 1.01325/0.09985 | 30/70 | 30m/25 | comply | comply | -0.009813475 |
| 1.01325/0.09985 | 30/70 | 40m/20 | comply | comply | -0.009806399 |
| 1.01325/0.09985 | 30/70 | 45m/30 | comply | comply | -0.004361605 |
| 1.01325/0.09985 | 30/70 | 50m/25 | comply | comply | -0.004197223 |
| 1.01325/0.09985 | 40/85 | 30m/25 | comply | comply | -0.016561507 |
| 1.01325/0.09985 | 40/85 | 40m/20 | comply | comply | -0.016839724 |
| 1.01325/0.09985 | 40/85 | 45m/30 | comply | comply | -0.008453987 |
| 1.01325/0.09985 | 40/85 | 50m/25 | comply | comply | -0.009459991 |
| 1.01325/0.09985 | 50/80 | 30m/25 | comply | comply | -0.020320091 |
| 1.01325/0.09985 | 50/80 | 40m/20 | comply | comply | -0.012016723 |
| 1.01325/0.09985 | 50/80 | 45m/30 | comply | comply | -0.010254115 |
| 1.01325/0.09985 | 50/80 | 50m/25 | comply | comply | -0.011592090 |

Raw files of every gfdeco.f run (original and one-factor variant): `scripts/native_variants_out/baker_io/<variant>_<GF_low>_<GF_high>_<levels>_<depth>_<minutes>/` with GFDECO.SET, GFDECO.IN, GFDECO.OUT and DIVEDATA.OUT. "Printed run times" are the whole-minute run times printed by the program at the end of each stop; "physical waits" are the time spent at each stop depth, i.e. the run-time increment minus the travel from the previous depth at 10 m/min. Stop minutes in the manuscript are sums of physical waits.

---

# pressure_maps_90.py output: the 90 reconstruction schedules under four pressure maps

Schedules and anchors unchanged; tissues start in equilibrium at the stated surface pressure; C-1b coefficients, N₂ 0.79, vapour 0.0627 bar.

| map (surface bar, bar/m) | setting | g* > GF_high | pair violated | violated by reconstruction |
|---|---|---:|---:|---|
| 1, 0.1 | 30/70 | 9 | 10 | hwOS 5, DecoTengu(16C) 5 |
| 1, 0.1 | 40/85 | 6 | 8 | hwOS 5, DecoTengu(16C) 3 |
| 1, 0.1 | 50/80 | 9 | 10 | hwOS 5, DecoTengu(16C) 5 |
| 1, 0.09985 | 30/70 | 9 | 10 | hwOS 5, DecoTengu(16C) 5 |
| 1, 0.09985 | 40/85 | 5 | 8 | hwOS 5, DecoTengu(16C) 3 |
| 1, 0.09985 | 50/80 | 8 | 9 | hwOS 5, DecoTengu(16C) 4 |
| 1.01325, 0.1 | 30/70 | 6 | 6 | hwOS 5, DecoTengu(16C) 1 |
| 1.01325, 0.1 | 40/85 | 5 | 5 | hwOS 5 |
| 1.01325, 0.1 | 50/80 | 5 | 6 | hwOS 5, DecoTengu(16C) 1 |
| 1.01325, 0.09985 | 30/70 | 5 | 5 | hwOS 5 |
| 1.01325, 0.09985 | 40/85 | 5 | 5 | hwOS 5 |
| 1.01325, 0.09985 | 50/80 | 5 | 5 | hwOS 5 |

---

# external_schedules.py output

| source | schedule | replay convention | g* | witness | verdict at 80/80 (TR rows) |
|---|---|---|---:|---|---|
| DecoTengu 0.14.1 usage example (ZH-L16B-GF 30/85) | 35 m/40 min, stops [(18, 1), (15, 1), (12, 4), (9, 6), (6, 10), (3, 22)] | descent 20 m/min included in 40 min; ascent 10 m/min | 0.9310 | 0 m, c7 | - |
| DecoTengu 0.14.1 usage example (ZH-L16C-GF 30/85) | 35 m/40 min, stops [(18, 1), (15, 1), (12, 4), (9, 6), (6, 14), (3, 26)] | descent 20 m/min included in 40 min; ascent 10 m/min | 0.8511 | 0 m, c7 | - |
| Salm & Rozenblat TR 2026_04 slide 7, G2 TEK planner (80/80) | 42 m/27 min air, stops [(12, 2), (9, 9), (6, 16), (3, 26)] | instantaneous descent, 27 min at depth; constant ascent at the reported mean rate 7 m/min | 0.7503 | 0 m, c7 | comply |
| Salm & Rozenblat TR 2026_04 slide 7, G2 TEK planner (80/80) | 42 m/27 min air, stops [(12, 2), (9, 9), (6, 16), (3, 26)] | 18 m/min descent, then 27 min at depth; constant ascent at the reported mean rate 7 m/min | 0.7779 | 0 m, c7 | comply |
| Salm & Rozenblat TR 2026_04 slide 7, G2 TEK planner (80/80) | 42 m/27 min air, stops [(12, 2), (9, 9), (6, 16), (3, 26)] | 18 m/min descent included in 27 min; constant ascent at the reported mean rate 7 m/min | 0.7222 | 0 m, c7 | comply |
| Salm & Rozenblat TR 2026_04 slide 7, Perdix planner (80/80) | 42 m/27 min air, stops [(12, 1), (9, 5), (6, 10), (3, 24)] | instantaneous descent, 27 min at depth; constant ascent at the reported mean rate 14 m/min | 0.8052 | 0 m, c7 | violate |
| Salm & Rozenblat TR 2026_04 slide 7, Perdix planner (80/80) | 42 m/27 min air, stops [(12, 1), (9, 5), (6, 10), (3, 24)] | 18 m/min descent, then 27 min at depth; constant ascent at the reported mean rate 14 m/min | 0.8390 | 0 m, c7 | violate |
| Salm & Rozenblat TR 2026_04 slide 7, Perdix planner (80/80) | 42 m/27 min air, stops [(12, 1), (9, 5), (6, 10), (3, 24)] | 18 m/min descent included in 27 min; constant ascent at the reported mean rate 14 m/min | 0.7706 | 0 m, c7 | comply |
| Salm & Rozenblat TR 2026_04 slide 7, iX3M 2 planner (80/80) | 42 m/27 min air, stops [(12, 3), (9, 6), (6, 8), (3, 19)] | instantaneous descent, 27 min at depth; constant ascent at the reported mean rate 10.5 m/min | 0.8807 | 0 m, c6 | violate |
| Salm & Rozenblat TR 2026_04 slide 7, iX3M 2 planner (80/80) | 42 m/27 min air, stops [(12, 3), (9, 6), (6, 8), (3, 19)] | 18 m/min descent, then 27 min at depth; constant ascent at the reported mean rate 10.5 m/min | 0.9141 | 0 m, c7 | violate |
| Salm & Rozenblat TR 2026_04 slide 7, iX3M 2 planner (80/80) | 42 m/27 min air, stops [(12, 3), (9, 6), (6, 8), (3, 19)] | 18 m/min descent included in 27 min; constant ascent at the reported mean rate 10.5 m/min | 0.8500 | 0 m, c6 | violate |
| Salm & Rozenblat TR 2026_04 slide 7, G2 TEK planner (80/80), fresh-water depths | 42 m/27 min air, stops at 12/9/6/3 m displayed | instantaneous descent, 27 min at depth; displayed depths × 0.0980665 bar/m | 0.7273 | 0 m, c7 | comply |
| Salm & Rozenblat TR 2026_04 slide 7, G2 TEK planner (80/80), fresh-water depths | 42 m/27 min air, stops at 12/9/6/3 m displayed | 18 m/min descent, then 27 min at depth; displayed depths × 0.0980665 bar/m | 0.7544 | 0 m, c7 | comply |
| Salm & Rozenblat TR 2026_04 slide 7, G2 TEK planner (80/80), fresh-water depths | 42 m/27 min air, stops at 12/9/6/3 m displayed | 18 m/min descent included in 27 min; displayed depths × 0.0980665 bar/m | 0.6997 | 0 m, c7 | comply |
| Salm & Rozenblat TR 2026_04 slide 7, Perdix planner (80/80), fresh-water depths | 42 m/27 min air, stops at 12/9/6/3 m displayed | instantaneous descent, 27 min at depth; displayed depths × 0.0980665 bar/m | 0.7814 | 5.88399 m, c4 | comply |
| Salm & Rozenblat TR 2026_04 slide 7, Perdix planner (80/80), fresh-water depths | 42 m/27 min air, stops at 12/9/6/3 m displayed | 18 m/min descent, then 27 min at depth; displayed depths × 0.0980665 bar/m | 0.8143 | 0 m, c7 | violate |
| Salm & Rozenblat TR 2026_04 slide 7, Perdix planner (80/80), fresh-water depths | 42 m/27 min air, stops at 12/9/6/3 m displayed | 18 m/min descent included in 27 min; displayed depths × 0.0980665 bar/m | 0.7501 | 8.82598 m, c3 | comply |
| Salm & Rozenblat TR 2026_04 slide 7, iX3M 2 planner (80/80), fresh-water depths | 42 m/27 min air, stops at 12/9/6/3 m displayed | instantaneous descent, 27 min at depth; displayed depths × 0.0980665 bar/m | 0.8564 | 0 m, c6 | violate |
| Salm & Rozenblat TR 2026_04 slide 7, iX3M 2 planner (80/80), fresh-water depths | 42 m/27 min air, stops at 12/9/6/3 m displayed | 18 m/min descent, then 27 min at depth; displayed depths × 0.0980665 bar/m | 0.8880 | 0 m, c7 | violate |
| Salm & Rozenblat TR 2026_04 slide 7, iX3M 2 planner (80/80), fresh-water depths | 42 m/27 min air, stops at 12/9/6/3 m displayed | 18 m/min descent included in 27 min; displayed depths × 0.0980665 bar/m | 0.8263 | 0 m, c6 | violate |

Published values (sources): stop depths and minutes, and mean ascent rates (Salm & Rozenblat). Not published: the pressure path between stops and the descent convention; the GF values above are this study's rescoring. The report states that the three computers were set to fresh water (TR 2026_04, slide 4); how displayed depth maps to pressure is this study's assumption: the main rows read the displayed depths at 10 m = 1 bar, the fresh-water rows at 0.0980665 bar/m.

---

# extra_checks.py output: move-permission rule, pressure conversion, hwOS own conversion and the official DecoTengu example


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
