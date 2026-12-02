# impl_maxgf.py output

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
