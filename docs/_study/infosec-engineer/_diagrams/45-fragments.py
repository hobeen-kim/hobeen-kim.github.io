"""CH45 2절 전체 길이 3,028인 패킷을 MTU 1,500에서 세 조각으로 나누기 (light/dark PNG)."""
from _common import diagram

TOTAL, MTU, IHL = 3028, 1500, 20
HEAD = 6.6
# 셋째 조각의 48바이트는 실제 비율로 그리면 보이지 않아 폭을 따로 정한다
WIDTHS = (30.0, 30.0, 9.0)


def pieces():
    left, per, out, off = TOTAL - IHL, (MTU - IHL) // 8 * 8, [], 0
    while left > 0:
        size = min(per, left)
        left -= size
        out.append((size, off, 1 if left else 0))
        off += size
    return out


def draw(d):
    P = d.P
    parts = pieces()

    # 원래 패킷
    x0 = (100 - HEAD - sum(WIDTHS)) / 2
    d.text(x0, 44.2, f"원래 패킷: 전체 길이 {TOTAL:,}바이트 (헤더 {IHL}, 데이터 {TOTAL - IHL:,})", size=12, ha="left")
    d.box(x0, 33.2, HEAD, 7.4, P["gray"], r=0.02)
    d.text(x0 + HEAD / 2, 36.9, "헤더\n20", size=11)
    x = x0 + HEAD
    d.box(x, 33.2, sum(WIDTHS), 7.4, P["blue"], r=0.02)
    cuts, edge = [], x
    for (size, _, _), w in zip(parts, WIDTHS):
        cuts.append((edge, w))
        d.text(edge + w / 2, 36.9, f"{size:,}", size=12)
        edge += w
    for cx, _ in cuts[1:]:
        d.ax.plot([cx, cx], [33.4, 40.4], color=P["accent"], lw=1.6, ls=(0, (4, 3)), zorder=6)

    # 조각 셋
    gap = 3.0
    fx = (100 - sum(HEAD + w for w in WIDTHS) - gap * 2) / 2
    for (size, off, mf), (cx, w), name in zip(parts, cuts, ("첫째", "둘째", "셋째")):
        d.arrow(cx + w / 2, 32.4, fx + HEAD + w / 2, 26.4, lw=1.6)
        d.box(fx, 18.0, HEAD, 7.4, P["gray"], r=0.02)
        d.text(fx + HEAD / 2, 21.7, "헤더\n20", size=11)
        d.box(fx + HEAD, 18.0, w, 7.4, P["blue"], r=0.02)
        d.text(fx + HEAD + w / 2, 21.7, f"{size:,}", size=12)
        mid = fx + (HEAD + w) / 2
        d.text(mid, 14.8, f"{name} 조각", size=11, color=P["dim"])
        d.text(mid, 11.3, f"전체 길이 {size + IHL:,}", size=11.5)
        d.text(mid, 7.8, f"조각 오프셋 {off // 8}", size=11.5, color=P["accent"])
        d.text(mid, 4.3, f"MF {mf}", size=11.5)
        fx += HEAD + w + gap


diagram("45-fragments", draw, w=10.8, h=4.9, ymax=47)
