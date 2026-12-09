"""Aggregate per-chunk psi_ap JSONL into cumulative grid JSONL + stats."""
import glob, gzip, json, math, os

TMP = os.path.join(os.environ['TEMP'], 'gcert', 'out')
parts = sorted(glob.glob(os.path.join(TMP, 'part_*.jsonl')))
recs = []
for p in parts:
    with open(p, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                recs.append(json.loads(line))
print(f'{len(parts)} parts, {len(recs)} records')
recs.sort(key=lambda r: (r['q'], r['lo']))

out = os.path.join(TMP, 'psi_ap_grid.jsonl.gz')
cur_q = None
acc = None
worst = {}
gmax = (0.0, None)
bad = 0
nline = 0
with gzip.open(out, 'wt', encoding='utf-8') as g:
    for r in recs:
        q, lo, hi, s = r['q'], r['lo'], r['hi'], r['s']
        if q != cur_q:
            cur_q, acc = q, [0.0] * q
        for i, v in enumerate(s):
            acc[i] += v
        g.write(json.dumps({'q': q, 'x': hi, 's': [round(v, 6) for v in acc]}) + '\n')
        nline += 1
        if hi >= 100000000000:
            units = [a for a in range(1, q) if math.gcd(a, q) == 1]
            inv = 1.0 / len(units)
            root = 4.0 * math.sqrt(hi)
            for a in units:
                ratio = abs(acc[a] - hi * inv) / root
                if ratio > gmax[0]:
                    gmax = (ratio, (q, a, hi))
                if ratio > 1.745:
                    bad += 1
                if ratio > worst.get(q, 0.0):
                    worst[q] = ratio
print(f'wrote {nline} lines -> {out} ({os.path.getsize(out)} bytes)')
stats = {
    'records': len(recs),
    'lines': nline,
    'max_ratio_err_over_4sqrtx': round(gmax[0], 5),
    'argmax': gmax[1],
    'count_ratio_gt_1.745': bad,
    'worst_per_q': {str(q): round(v, 5) for q, v in sorted(worst.items())},
}
with open(os.path.join(TMP, 'stats.json'), 'w', encoding='utf-8') as f:
    json.dump(stats, f, indent=1)
print(json.dumps({k: stats[k] for k in ('max_ratio_err_over_4sqrtx', 'argmax', 'count_ratio_gt_1.745')}, indent=1))
