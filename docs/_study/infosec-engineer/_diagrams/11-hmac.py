"""CH11 2절 HMAC의 구조: 안쪽 해시의 결과를 바깥쪽 해시에 한 번 더 넣는다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11.4, 33
INNER, OUTER = 24, 8
BH = 7.2


def draw(d):
    P = d.P

    def node(x1, x2, y, label, color, ec=None, lw=1.4):
        d.box(x1, y - BH / 2, x2 - x1, BH, P[color], ec=P[ec] if ec else None, lw=lw)
        d.text((x1 + x2) / 2, y, label, size=11.5)

    d.text(4.5, INNER, "안쪽", size=11.5, color=P["dim"])
    d.text(4.5, OUTER, "바깥쪽", size=11.5, color=P["dim"])
    # 이어 붙인 두 칸이 해시 함수에 들어간다
    node(10, 29, INNER, "키 XOR ipad\n(64바이트)", "gray")
    node(29.6, 46, INNER, "글", "green")
    node(10, 29, OUTER, "키 XOR opad\n(64바이트)", "gray")
    node(29.6, 46, OUTER, "안쪽 해시값\n(32바이트)", "blue")
    for y in (INNER, OUTER):
        node(54.5, 69.5, y, "해시 함수", "purple")
        d.arrow(46.6, y, 54.0, y, color=P["edge"])
        d.arrow(70.1, y, 78.4, y, color=P["edge"])
    node(79, 96, INNER, "안쪽 해시값\n(32바이트)", "blue")
    node(79, 96, OUTER, "MAC\n(32바이트)", "blue", ec="accent", lw=2.6)
    mid = (INNER + OUTER) / 2
    d.path([(87.5, INNER - BH / 2 - 0.2), (87.5, mid), (37.8, mid), (37.8, OUTER + BH / 2 + 0.2)], color=P["accent"], lw=2)


diagram("11-hmac", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
