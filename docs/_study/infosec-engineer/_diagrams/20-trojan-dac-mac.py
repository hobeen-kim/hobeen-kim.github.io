"""CH20 2절, 3절 소라가 돌린 프로그램이 회원 명단을 옮기려 할 때 임의적과 강제적 접근통제 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 43
H = 9.0
# 상자의 왼쪽과 폭: 회원 명단, 도구, 공유 폴더, 준호
LIST, TOOL, SHARE, JUNHO = (1.5, 17), (31.5, 21), (65.5, 17), (89.5, 9)


def draw(d):
    P, ax = d.P, d.ax

    def node(spot, y, s, color, ec=None):
        x, w = spot
        d.box(x, y, w, H, P[color], ec=P[ec] if ec else None, lw=2.0 if ec else 1.4)
        d.text(x + w / 2, y + H / 2, s, size=SIZE)

    def flow(a, b, y, label, blocked=False):
        x1, x2 = a[0] + a[1] + 0.4, b[0] - 0.4
        mid = y + H / 2
        if blocked:
            stop = x2 - 3.4
            d.arrow(x1, mid, stop, mid, color=P["orange"], ls="--")
            ax.plot([stop + 0.9] * 2, [mid - 3.2, mid + 3.2], color=P["accent"], lw=4.2, solid_capstyle="round", zorder=5)
        else:
            d.arrow(x1, mid, x2, mid, color=P["orange"])
        d.text((x1 + x2) / 2 - (1.2 if blocked else 0), mid + 2.4, label, size=SIZE - 0.5,
               color=P["accent"] if blocked else P["dim"])

    # 임의적 접근통제
    d.text(1.5, 40.4, "임의적 접근통제: 소라의 권한이면 통한다", size=SIZE + 1, color=P["text"], ha="left", weight="bold")
    y = 27.4
    node(LIST, y, "회원 명단", "green")
    node(TOOL, y, "재고 정리 도구\n(소라의 권한)", "brown")
    node(SHARE, y, "공유 폴더", "green")
    node(JUNHO, y, "준호", "gray")
    flow(LIST, TOOL, y, "읽기 허용")
    flow(TOOL, SHARE, y, "쓰기 허용")
    flow(SHARE, JUNHO, y, "읽기")

    ax.plot([1, 99], [22.4, 22.4], color=P["edge"], lw=1.0, zorder=1)

    # 강제적 접근통제
    d.text(1.5, 18.2, "강제적 접근통제: 시스템이 등급을 견준다", size=SIZE + 1, color=P["text"], ha="left", weight="bold")
    y = 5.0
    node(LIST, y, "회원 명단\n[대외비]", "green")
    node(TOOL, y, "재고 정리 도구\n[대외비]", "brown")
    node(SHARE, y, "공유 폴더\n[공개]", "green")
    node(JUNHO, y, "준호", "gray")
    flow(LIST, TOOL, y, "읽기 허용")
    flow(TOOL, SHARE, y, "쓰기 거부", blocked=True)


diagram("20-trojan-dac-mac", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
