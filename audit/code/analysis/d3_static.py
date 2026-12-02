import re, sys
from mpmath import mp, mpf, power
mp.dps = 40
src = open(sys.argv[1]).read()
def arr(name):
    m = re.search(r'const float ' + name + r'\[\]\s*=\s*\{(.*?)\};', src, re.S)
    return [x.strip().rstrip('f') for x in m.group(1).split(',') if x.strip()]
hl = {'N2': [mpf(x) for x in arr('buehlmann_N2_t_halflife')], 'He': [mpf(x) for x in arr('buehlmann_He_t_halflife')]}
names = re.findall(r'const float float_buehlmann_(N2|He)_factor_expositon_(\w+)\[\]', src)
tot = 0; bad = []; worst = 0
for g, suf in names:
    m = re.match(r'(\d+)_second', suf)
    if m: t = int(m.group(1))
    elif suf == 'one_second': t = 1
    else:
        t = {'one_minute': 60, 'five_minutes': 300, 'one_hour': 3600}.get(suf)
    if t is None: print('skip', suf); continue
    vals = arr(f'float_buehlmann_{g}_factor_expositon_{suf}')
    for i, v in enumerate(vals):
        ex = 1 - power(2, -mpf(t) / (60 * hl[g][i]))
        rel = (mpf(v) - ex) / ex; tot += 1
        worst = max(worst, abs(rel)) if abs(rel) <= 1e-4 else worst
        if abs(rel) > 1e-4: bad.append((g, suf, t, i + 1, v, float(rel)))
print('tables', len(names), 'coeffs', tot)
for b in bad: print('BAD', b)
print('max |rel| among the rest', float(worst))
