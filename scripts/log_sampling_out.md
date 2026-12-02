# log_sampling.py output

Source: DecoTengu 0.14.1 ZH_L16C_GF, 40/85, 50 m/25 min; anchor 21 m; 592 samples every 10 s; sample checksum 11591dc10aadf558…

| depth at t = 5905 s (unobserved) | last two rates (m/min) | samples identical | rate condition | g* | least GF_high at 0.40 | verdict at 40/85 |
|---|---|---|---|---|---|---|
| A: 5/6 m | 10 + 10 | True | True | [0.850010294652, 0.850010294653] | [0.850010294652, 0.850010294653] | violate |
| B: 2/3 m | 12 + 8 | True | True | [0.849986634744, 0.849986634745] | [0.849986634744, 0.849986634745] | comply |
| C: 1 m | 8 + 12 | True | True | [0.850033954560, 0.850033954561] | [0.850033954560, 0.850033954561] | violate |

Every continuation of the last 10 s (ascent speed 8-12 m/min a.e., path fixed up to 5900 s):
- prefix: least GF_high at 0.40 < 0.841690, g* < 0.778592
- last interval: dN/dt > 0.774729 bar/min (pair, H in [0.849, 0.851]) and > 0.824252 bar/min (constant GF) in every compartment: the last interval binds at surfacing
- least GF_high at 0.40 over all continuations: from [0.849986634744, 0.849986634745] (B) to [0.850033954560, 0.850033954561] (C), every value attained
- verdict at GF_high 0.84998: violates for every continuation; 0.85: either; 0.85004: complies for every continuation

Initial tissue state (air, 18 m/min down, 9 m/min up): 18 m/41 min
- from surface equilibrium: g* in [0.804347081163, 0.804347081164] (compartment 4): complies at constant GF 0.85
- after 18 m/35 min (g* [0.736419408760, 0.736419408761]) and 60 min at the surface: g* in [0.859005614049, 0.859005614050] (compartment 6): violates 0.85
