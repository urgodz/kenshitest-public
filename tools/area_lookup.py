"""Which named location (BIOME_GROUP) is a world position in?

Calibrated on the first in-game probe (Kingdom_probe.txt, 304 towns, 63 engine areas, 93.5 % of towns land on the
majority colour of their own engine area):

    pixel_x = floor((x + 147456) / 1152)        pixel_y = floor((z + 147456) / 1152)        (no flip)

areasmap.tga is 256 x 256: one pixel = 1152 world units; the map spans -147456 .. +147456 on both axes.
(The zone grid of the engine is 4608 units: zone (20, 32) covers x -55296..-50688, z 0..4608; zone 32 is the origin.
 4608 / 1152 = 4 pixels per zone.)

Usage as a library: name_at(x, z). As a script: python area_lookup.py <Kenshi data folder> <Kingdom_probe.txt> <out folder>
writes towns_regions.json (every town of the probe with the location it stands in) and areas_of_factions.json.
"""
import collections, json, os, re, sys
from PIL import Image

STEP = 1152.0
HALF = 147456.0

class AreaMap:
    def __init__(self, data):
        self.im = Image.open(os.path.join(data, 'newland', 'land', 'areasmap.tga')).convert('RGB')
        self.px = self.im.load()
        import fcs
        types = [l.split(' ', 1)[1] for l in open(os.path.join(os.path.dirname(__file__), 'types.txt')).read().split('\n')]
        self.names = {}
        for f in ('gamedata.base', 'Newwworld.mod', 'rebirth.mod'):
            for r in fcs.read(os.path.join(data, f))[1]:
                if types[r['type']] == 'BIOME_GROUP' and 'index' in r['int']:
                    self.names[r['int']['index']] = r['name']

    def pixel(self, x, z):
        u, v = int((x + HALF) // STEP), int((z + HALF) // STEP)
        return (u, v) if 0 <= u < 256 and 0 <= v < 256 else None

    def index_at(self, x, z):
        p = self.pixel(x, z)
        if not p: return None
        r, g, b = self.px[p]
        return (r << 16) | (g << 8) | b

    def name_at(self, x, z):
        i = self.index_at(x, z)
        return None if i is None else self.names.get(i, '?')

def main(data, probe, out):
    am = AreaMap(data)
    txt = open(probe, encoding='utf-8', errors='replace').read()
    towns = []
    for l in txt.split('== towns')[1].split('\n==')[0].split('\n'):
        m = re.search(r'^(.*?)\s+(\S+-\S+|\S+)\s+type (\d+)\s+pos \(\s*(-?\d+)\s+(-?\d+)\s+(-?\d+)\).*?radius\s+(\d+)\s+owner (.*?) \((\S+)\)\s+area ([0-9A-F]+)', l)
        if m:
            x, z = int(m[4]), int(m[6])
            towns.append({'name': m[1].strip(), 'sid': m[2], 'type': int(m[3]), 'x': x, 'z': z, 'radius': int(m[7]),
                          'owner': m[8], 'owner_sid': m[9], 'engine_area': m[10], 'location': am.name_at(x, z)})
    # engine area -> majority location name
    votes = collections.defaultdict(collections.Counter)
    for t in towns:
        if t['radius'] > 0: votes[t['engine_area']][t['location']] += 1
    area_name = {a: c.most_common(1)[0][0] for a, c in votes.items()}
    agree = sum(c.most_common(1)[0][1] for c in votes.values()); total = sum(sum(c.values()) for c in votes.values())
    os.makedirs(out, exist_ok=True)
    json.dump({'step': STEP, 'half': HALF, 'agreement': round(agree / total, 3), 'towns': towns},
              open(os.path.join(out, 'towns_regions.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    fac = []
    for l in txt.split('== factions')[1].split('\n==')[0].split('\n'):
        m = re.search(r'^(.*?)\s+(\S+)\s+relation with you\s+(-?[\d.]+).*?home areas (\d+), no-go (\d+):(.*)$', l)
        if m:
            ptrs = m[6].split()
            fac.append({'faction': m[1].strip(), 'sid': m[2], 'relation': float(m[3]), 'home_areas': int(m[4]), 'no_go': int(m[5]),
                        'home_locations': sorted(set(area_name.get(p, p) for p in ptrs))})
    json.dump(fac, open(os.path.join(out, 'areas_of_factions.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('%d towns, %d engine areas, agreement %.1f %%, %d factions' % (len(towns), len(votes), 100.0 * agree / total, len(fac)))
    bad = [(a, c) for a, c in votes.items() if len(c) > 1]
    for a, c in bad[:12]: print('  mixed area', a, dict(c))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
