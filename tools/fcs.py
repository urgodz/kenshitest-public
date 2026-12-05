"""Reader for Kenshi FCS data files (gamedata.base, *.mod), format versions 16 (gamedata.base, Newwworld.mod) and 17 (rebirth.mod, Dialogue.mod).
Usage: python fcs.py <file> [--summary]
Layout (found empirically on gamedata.base 1.0.68 and checked by consuming the whole file):
  header: i32 version(16), i32 modVersion, str author, str description, str dependencies, str referenced,
          i32 x, i32 recordCount
  record: i32 pre (0),i32 type, i32 id, str name, str stringID, i32 changeType,
          dicts: bool(str,u8) float(str,f32) int(str,i32) vec3(str,3*f32) vec4(str,4*f32) string(str,str) file(str,str)
          refs: i32 n x (str category, i32 m x (str sid, i32 v0, v1, v2))
          instances: i32 n x (str id, str target, 3*f32 pos, 4*f32 rot, i32 k x str state)
"""
import struct, sys

class R:
    def __init__(s, b): s.b, s.p = b, 0
    def i(s): v = struct.unpack_from('<i', s.b, s.p)[0]; s.p += 4; return v
    def f(s): v = struct.unpack_from('<f', s.b, s.p)[0]; s.p += 4; return v
    def u8(s): v = s.b[s.p]; s.p += 1; return v
    def s(s):
        n = s.i()
        if n < 0 or n > 100000 or s.p + n > len(s.b): raise ValueError('bad string len %d at %d' % (n, s.p))
        v = s.b[s.p:s.p + n].decode('utf-8', 'replace'); s.p += n; return v

def read(path):
    r = R(open(path, 'rb').read())
    h = {'version': r.i(), 'modVersion': r.i()}
    if h['version'] >= 17:   # i32 flags, author, description, dependencies, then 14 bytes (empty string, an int 9 and 6 bytes)
        h['flags'] = r.i(); h['author'] = r.s(); h['desc'] = r.s(); h['deps'] = r.s(); h['refs'] = ''; r.p += 14
    else:
        h['author'] = r.s(); h['desc'] = r.s(); h['deps'] = r.s(); h['refs'] = r.s()
    h['x'], h['count'] = r.i(), r.i()
    recs = []
    for n in range(h['count']):
        d = {'pre': r.i(), 'type': r.i(), 'id': r.i(), 'name': r.s(), 'sid': r.s(), 'change': r.i()}
        d['bool'] = {r.s(): r.u8() for _ in range(r.i())}
        d['float'] = {r.s(): r.f() for _ in range(r.i())}
        d['int'] = {r.s(): r.i() for _ in range(r.i())}
        d['vec3'] = {r.s(): (r.f(), r.f(), r.f()) for _ in range(r.i())}
        d['vec4'] = {r.s(): (r.f(), r.f(), r.f(), r.f()) for _ in range(r.i())}
        d['str'] = {r.s(): r.s() for _ in range(r.i())}
        d['file'] = {r.s(): r.s() for _ in range(r.i())}
        d['refs'] = {}
        for _ in range(r.i()):
            cat = r.s(); d['refs'][cat] = [(r.s(), r.i(), r.i(), r.i()) for _ in range(r.i())]
        d['inst'] = []
        for _ in range(r.i()):
            iid, tgt = r.s(), r.s()
            pos = (r.f(), r.f(), r.f()); rot = (r.f(), r.f(), r.f(), r.f())
            d['inst'].append((iid, tgt, pos, rot, [r.s() for _ in range(r.i())]))
        recs.append(d)
    return h, recs, r.p == len(r.b)

if __name__ == '__main__':
    h, recs, ok = read(sys.argv[1])
    print(h, len(recs), 'consumed whole file:', ok)
