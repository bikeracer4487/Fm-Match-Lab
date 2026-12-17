"""Carry the host's code and data RVAs from one FM27 Mac build to the next on the arm64 slice (local files only).

The arm64 twin of update_rvas.py (which reads x86_64 only), for a patch where the previous build's arm64 header exists.
Functions: the old function's instruction words, with PC-relative fields masked (B/BL, B.cond, CBZ/TBZ, ADR/ADRP,
literal loads), are compared with the new slice's function starts (LC_FUNCTION_STARTS). A unique hit is accepted;
otherwise the window grows, then the mask widens (immediate offsets of ADD/LDR/STR, which move when a record grows,
then MOVZ/MOVK), and remaining ties go to the candidate nearest the displacement of matched neighbours. Every function
is then checked through its callers: each old BL to it, in a caller matched the same way, gives the BL at the same
index in the new caller a vote.
Data (g_*, vt_*, tlv_*): every ADRP + ADD/LDR/STR pair that addresses the old item is found in old code, its function
is matched, and the pair at the same index in the new function gives the new address. Sites vote.
Output: JSON {name: {old, new, method, votes}} on stdout, in update_rvas.py's format. Nothing is written to the repo.

  python port/map/update_rvas_arm64.py OLD_ARM64_SLICE NEW_ARM64_SLICE OLD_ARM64_HEADER > <work>/<build>/rva_update_arm64.json

OLD_ARM64_HEADER is port/mac_host/fm27_mac_arm64_<old build>.h. Thin slices: lipo -thin arm64 game_plugin -output ...
"""
import bisect, json, re, struct, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_rvas import Image   # the Mach-O reader is architecture-neutral; its x86 disassembler is not used here

PCREL = [(0x7c000000, 0x14000000, 0x03ffffff),   # B, BL
         (0xff000010, 0x54000000, 0x00ffffe0),   # B.cond
         (0x7e000000, 0x34000000, 0x00ffffe0),   # CBZ, CBNZ
         (0x7e000000, 0x36000000, 0x0007ffe0),   # TBZ, TBNZ
         (0x1f000000, 0x10000000, 0x60ffffe0),   # ADR, ADRP
         (0x3b000000, 0x18000000, 0x00ffffe0)]   # LDR literal
OFFSETS = [(0x1f000000, 0x11000000, 0x007ffc00),   # ADD/SUB immediate (imm12, shift)
           (0x3b000000, 0x39000000, 0x003ffc00),   # LDR/STR unsigned immediate
           (0x3b200000, 0x38000000, 0x001ff000)]   # LDUR/STUR (imm9)
CONSTS = [(0x1f800000, 0x12800000, 0x001fffe0)]    # MOVN/MOVZ/MOVK


def masks(level):
    return PCREL + (OFFSETS if level >= 1 else []) + (CONSTS if level >= 2 else [])


def words(img, start, n):
    return np.frombuffer(img.read(start, 4 * n), dtype='<u4').copy()


def masked(w, level):
    w = w.copy()
    for sel, val, field in masks(level):
        hit = (w & sel) == val
        w[hit] &= ~np.uint32(field)
    return w


def find_function(old, new, start, anchors, near=0x400000):
    full = old.flen(start) // 4
    lo, hi = bisect.bisect_left(new.fstarts, start - near), bisect.bisect_right(new.fstarts, start + near)
    cands = new.fstarts[lo:hi]
    hits = []
    for level in (0, 1, 2):
        for n in (16, 40, 128, 512, full):
            n = min(n, full)
            ref = masked(words(old, start, n), level)
            hits = [c for c in cands if new.flen(c) // 4 >= n and np.array_equal(masked(words(new, c, n), level), ref)]
            if len(hits) == 1: return hits[0], f'signature{"" if level == 0 else "-loose" * level}:{4 * n}'
            if not hits or n == full: break
            cands = hits
        if hits: break
        cands = new.fstarts[lo:hi]
    if len(hits) > 1 and anchors:   # tie: nearest to the displacement of matched neighbours
        nearest = sorted(anchors, key=lambda a: abs(a[0] - start))[:4]
        delta = sorted(n - o for o, n in nearest)[len(nearest) // 2]
        return min(hits, key=lambda h: abs(h - (start + delta))), f'signature-tie({len(hits)})->neighbour-delta'
    return None, 'not-found'


def text_words(img):
    return np.frombuffer(img.text[:len(img.text) // 4 * 4], dtype='<u4')


def bl_sites(img, target):
    w = text_words(img).astype(np.int64)
    pos = img.text_addr + 4 * np.arange(len(w), dtype=np.int64)
    bl = (w & 0xfc000000) == 0x94000000
    imm = w & 0x03ffffff; imm = np.where(imm >= 1 << 25, imm - (1 << 26), imm)
    return [int(p) for p in pos[bl & (pos + 4 * imm == target)]]


def bl_target(word, pc):
    if (word & 0xfc000000) != 0x94000000: return None
    imm = word & 0x03ffffff
    return pc + 4 * (imm - (1 << 26) if imm >= 1 << 25 else imm)


def adrp_page(word, pc):
    if (word & 0x9f000000) != 0x90000000: return None
    imm = ((word >> 5) & 0x7ffff) << 2 | (word >> 29) & 3
    if imm >= 1 << 20: imm -= 1 << 21
    return (pc & ~0xfff) + (imm << 12)


def pair_target(ws, i, base, page):
    """The address an ADRP at ws[i] (register `base`, page `page`) forms with the next ADD/LDR/STR on that register."""
    for j in range(i + 1, min(i + 12, len(ws))):
        w = int(ws[j]); rn = (w >> 5) & 31
        if (w & 0xff800000) == 0x91000000 and rn == base:   # ADD x, x, #imm12 (shift 0)
            return j, page + ((w >> 10) & 0xfff)
        if (w & 0x3b000000) == 0x39000000 and rn == base:   # LDR/STR unsigned immediate, scaled by size
            size = w >> 30
            if (w >> 26) & 1: size = 4 if (w >> 23) & 1 and size == 0 else size   # SIMD/FP: 128-bit when opc says so
            return j, page + ((w >> 10) & 0xfff) * (1 << size)
        if (w & 0x1f000000) == 0x10000000 and (w & 31) == base: return None   # register rewritten by another ADR(P)
    return None


def data_sites(img, addr, span):
    w = text_words(img).astype(np.int64)
    pos = img.text_addr + 4 * np.arange(len(w), dtype=np.int64)
    adrp = (w & 0x9f000000) == 0x90000000
    imm = (((w >> 5) & 0x7ffff) << 2) | ((w >> 29) & 3); imm = np.where(imm >= 1 << 20, imm - (1 << 21), imm)
    page = (pos & ~0xfff) + (imm << 12)
    return [int(p) for p in pos[adrp & ((page == addr & ~0xfff) | (page == (addr + span - 1) & ~0xfff))]]


def match_fn(old, new, f, func_map):
    if f not in func_map:
        func_map[f], _ = find_function(old, new, f, [(o, n) for o, n in func_map.items() if n])
    return func_map[f]


def find_data(old, new, addr, func_map, limit=12, span=0x20):
    votes, used = {}, 0
    for site in data_sites(old, addr, span):
        f = old.func_of(site)
        if f is None or used >= limit: continue
        ows = words(old, f, old.flen(f) // 4); i = (site - f) // 4
        page = adrp_page(int(ows[i]), site); got = pair_target(ows, i, int(ows[i]) & 31, page)
        if not got or not addr <= got[1] < addr + span: continue
        nf = match_fn(old, new, f, func_map)
        if nf is None: continue
        nws = words(new, nf, new.flen(nf) // 4)
        if i >= len(nws): continue
        npage = adrp_page(int(nws[i]), nf + 4 * i)
        if npage is None: continue
        ngot = pair_target(nws, i, int(nws[i]) & 31, npage)
        if not ngot or ngot[0] != got[0]: continue
        cand = ngot[1] - (got[1] - addr)
        votes[cand] = votes.get(cand, 0) + 1; used += 1
    if not votes: return None, 'no-sites', {}
    best = max(votes, key=votes.get)
    return best, f'refs {votes[best]}/{sum(votes.values())}', {hex(k): v for k, v in votes.items()}


def find_by_callers(old, new, addr, func_map, limit=12):
    votes, used = {}, 0
    for site in bl_sites(old, addr):
        f = old.func_of(site)
        if f is None or f == addr or used >= limit: continue
        nf = match_fn(old, new, f, func_map)
        if nf is None: continue
        i = (site - f) // 4
        if 4 * i >= new.flen(nf): continue
        t = bl_target(int(words(new, nf + 4 * i, 1)[0]), nf + 4 * i)
        if t is None: continue
        votes[t] = votes.get(t, 0) + 1; used += 1
    if not votes: return None, 'no-callers', {}
    best = max(votes, key=votes.get)
    return best, f'refs {votes[best]}/{sum(votes.values())}', {hex(k): v for k, v in votes.items()}


def main():
    old, new = Image(sys.argv[1]), Image(sys.argv[2])
    names = {n: int(v, 16) for n, v in re.findall(r'^#define FM27_RVA_(\w+) (0x[0-9a-fA-F]+)', Path(sys.argv[3]).read_text(), re.M)
             if n.startswith(('fn_', 'g_', 'vt_', 'tlv_'))}
    out, func_map = {'_uuid': {'old': old.uuid, 'new': new.uuid}}, {}
    code = sorted((a, n) for n, a in names.items() if n.startswith('fn_'))
    for addr, name in code:
        if addr not in old.fset: out[name] = {'old': hex(addr), 'new': None, 'method': 'old address is not a function start'}; continue
        got, how = find_function(old, new, addr, [(o, n) for o, n in func_map.items() if n])
        func_map[addr] = got
        out[name] = {'old': hex(addr), 'new': hex(got) if got else None, 'method': how,
                     'old_len': old.flen(addr), 'new_len': new.flen(got) if got else None}
        print(name, out[name], file=sys.stderr, flush=True)
    for addr, name in code:   # callers vote for every function (check or rescue)
        got, how, votes = find_by_callers(old, new, addr, func_map)
        o = out[name]; o['callers'] = how; o['caller_votes'] = votes
        if got and o['new'] is None: o['new'], o['method'] = hex(got), 'callers ' + how
        elif got and o['new'] != hex(got):
            if 'tie' in o['method']: o['new'], o['method'] = hex(got), o['method'] + ' -> overridden by callers'
            else: o['conflict'] = True
        print(name, o, file=sys.stderr, flush=True)
    for name, addr in sorted(names.items(), key=lambda x: x[1]):
        if name.startswith('fn_'): continue
        got, how, votes = find_data(old, new, addr, func_map)
        out[name] = {'old': hex(addr), 'new': hex(got) if got else None, 'method': how, 'votes': votes}
        print(name, out[name], file=sys.stderr, flush=True)
    for seg in ('__TEXT', '__DATA_CONST', '__DATA'):
        o = next((s for s in old.segs if s[0] == seg), None); n = next((s for s in new.segs if s[0] == seg), None)
        if o and n: out['segment ' + seg] = {'old': [hex(o[1]), hex(o[1] + o[2])], 'new': [hex(n[1]), hex(n[1] + n[2])]}
    print(json.dumps(out, indent=1))


if __name__ == '__main__':
    main()
