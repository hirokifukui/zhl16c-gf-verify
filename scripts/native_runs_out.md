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
