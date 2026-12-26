"""Build one marker table for all 15 recordings from the Zenodo marker files.

Reads the interval-marker CSV (two files use ';' and European number formatting) and the JSON
file, and flags any disagreement in label or time between them.
Usage: python src/build_markers.py results/zenodo_openneuro_match.csv <Zenodo folder> results/markers.csv
"""
import csv, glob, hashlib, json, os, sys
from datetime import datetime


def num(s, semicolon):
    """'1.031.808.730' (microseconds with dot grouping) -> 1031.80873 s; plain floats unchanged."""
    s = s.strip()
    if semicolon and s.count('.') >= 2:
        return int(s.replace('.', '')) / 1e6
    return float(s.replace(',', '.'))


def read_csv(path):
    txt = open(path, encoding='utf-8-sig').read()
    semi = ';' in txt.splitlines()[0]
    rows = list(csv.DictReader(txt.splitlines(), delimiter=';' if semi else ','))
    return [dict(onset=num(r['latency'], semi), duration=num(r['duration'], semi), label=r['type']) for r in rows]


def read_json(path, start):
    out = []
    for m in json.load(open(path))['Markers']:
        t = datetime.fromisoformat(m['startDatetime']).timestamp()
        out.append(dict(t=t, label=m['label'].replace(' ', '_')))
    return sorted(out, key=lambda m: m['t'])


def main(match_csv, zen, out):
    files = [f for f in glob.glob(os.path.join(zen, '**', '*'), recursive=True) if os.path.isfile(f)]
    md5 = {hashlib.md5(open(f, 'rb').read()).hexdigest(): f for f in files if f.endswith('.edf')}
    rows, notes = [], []
    for m in csv.DictReader(open(match_csv)):
        sub = m['openneuro'].split('_')[0]; group = 'active' if 'activeai' in m['openneuro'] else 'passive'
        folder = os.path.dirname(md5[m['zenodo_md5']])
        c = [f for f in files if os.path.dirname(f) == folder and 'intervalMarker' in f]
        j = [f for f in files if os.path.dirname(f) == folder and f.endswith('.json')]
        cs = read_csv(c[0]) if c else None
        js = read_json(j[0], None) if j else None
        if cs is None:
            notes.append(f'{sub}: no marker CSV')
        if cs and js:
            if [x['label'] for x in cs] != [x['label'] for x in js]:
                notes.append(f"{sub}: labels differ CSV={[x['label'] for x in cs]} JSON={[x['label'] for x in js]}")
            if len(cs) == len(js):
                d = [(a['onset'] - cs[0]['onset']) - (b['t'] - js[0]['t']) for a, b in zip(cs, js)]
                notes.append(f'{sub}: largest CSV-JSON time difference {max(map(abs, d)):.4f} s')
        for k, x in enumerate(cs or []):
            rows.append(dict(sub=sub, group=group, i=k + 1, label=x['label'], onset_s=round(x['onset'], 4),
                             duration_s=round(x['duration'], 4), rec_len_s=int(m['n_compared']) / 256,
                             json_label=js[k]['label'] if js and k < len(js) else ''))
    with open(out, 'w', newline='') as fh:
        w = csv.DictWriter(fh, rows[0]); w.writeheader(); w.writerows(rows)
    print('\n'.join(notes)); print(len(rows), 'markers', len({r['sub'] for r in rows}), 'recordings')
    for r in rows:
        assert 0 <= r['onset_s'] <= r['rec_len_s'], r


if __name__ == '__main__':
    main(*sys.argv[1:4])
