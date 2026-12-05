"""Named map areas ("locations") of Kenshi, from the game's own data.

The game shows a location's name when you enter it. Its extent is a 256x256 colour map,
data/newland/land/areasmap.tga: every pixel's colour (R<<16|G<<8|B) is the `index` of a BIOME_GROUP
record (rebirth.mod / Newwworld.mod / gamedata.base), whose name is the location's name.

Usage: python areas.py <Kenshi data folder> <output folder>
Writes <out>/areas.json (name, colour index, pixel count, bounding box, centroid per area) and
<out>/areas.png (the map with names, 4x).
"""
import collections, json, os, sys
from PIL import Image, ImageDraw
import fcs

TYPES = [l.split(' ', 1)[1] for l in open(os.path.join(os.path.dirname(__file__), 'types.txt')).read().split('\n')]

def main(data, out):
    names = {}
    for f in ('gamedata.base', 'Newwworld.mod', 'rebirth.mod'):
        _, recs, _ = fcs.read(os.path.join(data, f))
        for r in recs:
            if TYPES[r['type']] == 'BIOME_GROUP' and 'index' in r['int']:
                names[r['int']['index']] = r['name']   # later files override earlier ones, as in the game
    im = Image.open(os.path.join(data, 'newland', 'land', 'areasmap.tga')).convert('RGB')
    w, h = im.size
    px = im.load()
    stats = collections.OrderedDict()
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            idx = (r << 16) | (g << 8) | b
            s = stats.setdefault(idx, {'index': idx, 'name': names.get(idx), 'pixels': 0, 'x0': x, 'x1': x, 'y0': y, 'y1': y, 'sx': 0, 'sy': 0})
            s['pixels'] += 1; s['sx'] += x; s['sy'] += y
            s['x0'] = min(s['x0'], x); s['x1'] = max(s['x1'], x); s['y0'] = min(s['y0'], y); s['y1'] = max(s['y1'], y)
    areas = []
    for s in sorted(stats.values(), key=lambda a: -a['pixels']):
        areas.append({'name': s['name'], 'index': s['index'], 'pixels': s['pixels'],
                      'bbox': [s['x0'], s['y0'], s['x1'], s['y1']], 'centroid': [round(s['sx'] / s['pixels'], 1), round(s['sy'] / s['pixels'], 1)]})
    os.makedirs(out, exist_ok=True)
    json.dump({'size': [w, h], 'areas': areas}, open(os.path.join(out, 'areas.json'), 'w'), indent=1)
    k = 4
    big = im.resize((w * k, h * k), Image.NEAREST)
    d = ImageDraw.Draw(big)
    for a in areas:
        if a['name'] and a['pixels'] > 30:
            cx, cy = a['centroid']
            d.text((cx * k - 3 * len(a['name']), cy * k - 5), a['name'], fill=(255, 255, 255))
    big.save(os.path.join(out, 'areas.png'))
    named = sum(1 for a in areas if a['name'])
    print('%d colours, %d named, %d unnamed (pixels %d)' % (len(areas), named, len(areas) - named, sum(a['pixels'] for a in areas if not a['name'])))
    for a in areas:
        if not a['name']: print('  unnamed colour', hex(a['index']), a['pixels'], 'px')

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
