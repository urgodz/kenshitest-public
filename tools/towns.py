"""List the towns of Kenshi (TOWN records of gamedata.base + Newwworld.mod + rebirth.mod, merged like the game does).

A mod record stores only the fields it changes, so records with the same stringID are merged field by field.
Usage: python towns.py <Kenshi data folder> <out.json>
"""
import json, os, sys
import fcs

TYPES = [l.split(' ', 1)[1] for l in open(os.path.join(os.path.dirname(__file__), 'types.txt')).read().split('\n')]
TOWN_TYPE = ['NEST', 'OUTPOST', 'TOWN', 'VILLAGE', 'RUINS', 'SLAVE_CAMP', 'MILITARY', 'PRISON', 'NEST_MARKER', 'POI', 'NULL']

def merged(data):
    out = {}
    for f in ('gamedata.base', 'Newwworld.mod', 'rebirth.mod'):
        for r in fcs.read(os.path.join(data, f))[1]:
            m = out.get(r['sid'])
            if m is None:
                out[r['sid']] = {k: (dict(v) if isinstance(v, dict) else v) for k, v in r.items()}
                continue
            for k in ('bool', 'float', 'int', 'vec3', 'vec4', 'str', 'file', 'refs'):
                m[k].update(r[k])
            if r['name']: m['name'] = r['name']
    return out

def main(data, out):
    allr = merged(data)
    fac = {s: r['name'] for s, r in allr.items() if TYPES[r['type']] == 'FACTION'}
    rows = []
    for t in allr.values():
        if TYPES[t['type']] != 'TOWN': continue
        ty = t['int'].get('type', 0)
        f = t['refs'].get('faction')
        res = t['refs'].get('residents', [])
        rows.append({'name': t['name'], 'sid': t['sid'], 'kind': TOWN_TYPE[ty] if ty < len(TOWN_TYPE) else str(ty),
                     'faction': fac.get(f[0][0], f[0][0]) if f else None, 'public': bool(t['bool'].get('is public', 0)),
                     'radius': t['float'].get('size radius', 0) * t['float'].get('town radius mult', 1),
                     'resident_groups': len(res), 'resident_total': sum(x[1] for x in res),
                     'variant': '(override)' in t['name'].lower() or ' copy' in t['name'].lower() or t['name'].lower().endswith('-copy')})
    json.dump(rows, open(out, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print(len(rows), 'towns')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
