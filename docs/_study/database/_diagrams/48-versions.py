"""48장 2절: 한 행의 버전 셋을 세 세션이 맨 위부터 내려가며 저마다 제게 맞는 것을 읽는다 (light/dark PNG).
빈 동그라미는 보고 지나친 버전, 화살표 끝이 읽은 버전이다."""
from _common import diagram

VX, VW, VH = 52.0, 46.0, 6.4
VERSIONS = [(25.0, "1,400원", "C가 고쳤다. 커밋 전"), (14.5, "1,300원", "B가 고쳤다. 커밋됨"), (4.0, "1,200원", "그 전의 값. 커밋됨")]
SESSIONS = [("세션 A", 3.0, 2), ("세션 B", 18.0, 1), ("세션 C", 33.0, 0)]


def draw(d):
    P = d.P
    d.text(VX, 34.6, "토마토 모종 행의 버전", size=10.5, color=P["dim"], ha="left")
    for i, (y, price, who) in enumerate(VERSIONS):
        d.box(VX, y, VW, VH, P["blue"])
        d.text(VX + 3, y + VH / 2, price, size=12, ha="left")
        d.text(VX + VW - 3, y + VH / 2, who, size=10, color=P["dim"], ha="right")
        if i:
            d.arrow(VX + VW / 2, VERSIONS[i - 1][0] - 0.3, VX + VW / 2, y + VH + 0.3, color=P["edge"], lw=1.4)
    mids = [y + VH / 2 for y, _, _ in VERSIONS]
    for name, x, stop in SESSIONS:
        cx = x + 6
        d.box(x, 33.0, 12, 5.0, P["gray"])
        d.text(cx, 35.5, name, size=11)
        d.path([(cx, 32.8), (cx, mids[stop]), (VX - 0.6, mids[stop])], lw=2.2)
        for m in mids[:stop]:
            d.ax.plot([cx], [m], "o", ms=11, mfc=P["bg"], mec=P["accent"], mew=2.0, zorder=6)


diagram("48-versions", draw, w=10, h=3.9, xmax=100, ymax=39)
