import numpy as np, glob, json
INTRO = 160; DT = 3  # sample of fault introduction (8 h), minutes per sample
def load(pat):
    d = {}
    for f in sorted(glob.glob(pat)):
        z = np.load(f); d.update({k: z[k] for k in z.files})
    return d
nor = load('normal.npz')
runs = [nor[k] for k in sorted(nor)]
train = np.vstack([r[20:] for r in runs[:6]]); calib = runs[6:]
mu, sd = train.mean(0), train.std(0); sd[sd == 0] = 1
Z = (train - mu) / sd
U, S, Vt = np.linalg.svd(Z, full_matrices=False)
var = S**2 / (len(Z) - 1); k = int(np.searchsorted(np.cumsum(var) / var.sum(), 0.90) + 1)
P, lam = Vt[:k].T, var[:k]
def stats(x):
    z = (x - mu) / sd; t = z @ P
    return (t**2 / lam).sum(1), ((z - t @ P.T)**2).sum(1)
cal = np.vstack([np.column_stack(stats(r[20:])) for r in calib])
lim = np.percentile(cal, 99, axis=0)
def first_alarm(s, start, n=3):
    e = s > 0
    for i in range(start, len(s) - n + 1):
        if e[i:i + n].all(): return i + n - 1
    return None
res = {}
for fault in (10, 13):
    d = load(f'idv{fault}_*.npz'); seeds = sorted({k.split('_')[0] for k in d})
    rows = []
    for s in seeds:
        xf, xn = d[f'{s}_{fault}'], d[f'{s}_0']
        diff = np.abs(xf - xn).max(1); on = int(np.nonzero(diff > 1e-10)[0][0])
        assert diff[:INTRO + 1].max() == 0
        row = {'seed': s, 'wait': (on - INTRO) * DT}
        for j, name in enumerate(('T2', 'SPE')):
            sf, sn = stats(xf)[j] - lim[j], stats(xn)[j] - lim[j]
            a = first_alarm(sf, INTRO + 1); an = first_alarm(sn, INTRO + 1)
            row[name] = None if a is None else {'intro': (a - INTRO) * DT, 'onset': (a - on) * DT,
                        'pre_onset': a < on, 'nominal_by_then': an is not None and an <= a}
        rows.append(row)
    res[fault] = rows
json.dump({'k': k, 'lim': lim.tolist(), 'res': res}, open('reanalysis.json', 'w'), indent=1)
print('PCA components', k, 'limits', lim.round(2))
for fault, rows in res.items():
    w = np.array([r['wait'] for r in rows])
    print(f'\nIDV {fault}: n={len(rows)} wait min/median/max = {w.min()}/{np.median(w)}/{w.max()}  >43: {(w>43).sum()}')
    for name in ('T2', 'SPE'):
        det = [r[name] for r in rows if r[name]]
        valid = [x for x in det if not x['pre_onset']]
        di = np.array([x['intro'] for x in valid]); do = np.array([x['onset'] for x in valid])
        share = np.array([(x['intro'] - x['onset']) / x['intro'] for x in valid if x['intro'] > 0])
        print(f"  {name}: detected {len(det)}/{len(rows)}, pre-onset {sum(x['pre_onset'] for x in det)}, "
              f"nominal alarm by then {sum(x['nominal_by_then'] for x in det)}; valid {len(valid)}: "
              f"median delay from intro {np.median(di) if len(di) else None}, from onset {np.median(do) if len(do) else None}, "
              f"median share of wait {np.median(share).round(2) if len(share) else None}")
