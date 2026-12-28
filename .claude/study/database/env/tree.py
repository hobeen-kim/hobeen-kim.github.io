"""InnoDB .ibd 파일에서 인덱스 나무의 층마다 페이지 수와 항목 수를 세고, 한 이메일을 찾아 내려가는 길을 보여 준다.

사용법: python3 -I tree.py member.ibd [찾을 이메일]
"""
import collections
import struct
import sys

PAGE = 16384
data = open(sys.argv[1], "rb").read()
want = sys.argv[2] if len(sys.argv) > 2 else None


def u16(p, o):
    return struct.unpack(">H", p[o:o + 2])[0]


def u32(p, o):
    return struct.unpack(">I", p[o:o + 4])[0]


pages = {}
for no in range(len(data) // PAGE):
    p = data[no * PAGE:(no + 1) * PAGE]
    if u16(p, 24) != 17855:          # FIL_PAGE_INDEX
        continue
    pages[no] = dict(page=p, n_recs=u16(p, 54), n_heap=(u16(p, 42) & 0x7FFF) - 2, level=u16(p, 64),
                     index=struct.unpack(">Q", p[66:74])[0], prev=u32(p, 8), next=u32(p, 12),
                     free=u16(p, 46), garbage=u16(p, 46 + 0), heap_top=u16(p, 40))

by = collections.defaultdict(list)
for no, i in pages.items():
    by[(i["index"], i["level"])].append(no)

print("index level pages  avg_recs min max  used%")
for (idx, lv), nos in sorted(by.items(), key=lambda x: (x[0][0], -x[0][1])):
    recs = [pages[n]["n_recs"] for n in nos]
    used = [pages[n]["heap_top"] / PAGE for n in nos]
    print(f"{idx:5d} {lv:5d} {len(nos):5d}  {sum(recs) / len(recs):8.1f} {min(recs):4d} {max(recs):4d}  {100 * sum(used) / len(used):.1f}")


def records(p, node):
    """이메일 인덱스의 레코드를 차례로 돌려준다: (이메일, 회원 번호, 자식 페이지 또는 None)."""
    off = 99                                     # infimum
    while True:
        nxt = struct.unpack(">h", p[off - 2:off])[0]
        off = (off + nxt) & 0xFFFF
        if off == 112:                           # supremum
            return
        ln = p[off - 6]                          # 이메일 길이(1바이트, 127자 이하)
        email = p[off:off + ln].decode()
        mid = struct.unpack(">Q", p[off + ln:off + ln + 8])[0] ^ (1 << 63)
        child = u32(p, off + ln + 8) if node else None
        yield email, mid, child


if want:
    idx = max(i for i, _ in by)
    top = max(lv for i, lv in by if i == idx)
    no = by[(idx, top)][0]
    while True:
        info = pages[no]
        recs = list(records(info["page"], info["level"] > 0))
        hit = 0
        for k, (e, m, c) in enumerate(recs):
            # utf8mb4_0900_ai_ci에서는 '@'가 숫자보다 앞이다. ASCII는 반대라서 바꿔 놓고 견준다
            if e.replace("@", "\x01") <= want.replace("@", "\x01"):
                hit = k
        print(f"\n[level {info['level']}] page {no}, entries {len(recs)}, prev {info['prev']}, next {info['next']}")
        lo, hi = max(0, hit - 5), min(len(recs), hit + 13)
        for k in list(range(0, min(3, len(recs)))) + ["..."] + list(range(lo, hi)) + ["..."] + list(range(max(0, len(recs) - 2), len(recs))):
            if k == "...":
                print("   ...")
                continue
            e, m, c = recs[k]
            print(f"  {k + 1:4d}{'*' if k == hit else ' '} {e:32s} id={m:<7d} child={c}")
        if info["level"] == 0:
            break
        no = recs[hit][2]
