"""중계 서버가 쥔 키와 그 키로 열리는 곳: 위의 둘은 있어야 하고 아래의 둘은 줄 까닭이 없다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    for x, t in ((11, "부르는 쪽"), (50, "중계 서버가 쥔 것"), (88, "그 키로 열리는 곳")):
        d.text(x, 44.6, t, size=11.2, weight="bold")

    d.box(32.5, 2, 35, 39, P["gray"], ec=P["orange"], lw=2.2)
    d.text(50, 38.4, "있어야 하는 것", size=9.8, color=P["dim"])
    d.text(50, 18.6, "줄 까닭이 없는 것", size=9.8, color=P["dim"])
    ax.plot([34.5, 65.5], [21.3, 21.3], color=P["edge"], lw=1, ls=(0, (4, 4)))

    rows = (
        (30.6, "모델 회사 A의 키", "모델 회사 A", "chip"),
        (23.4, "모델 회사 B의 키", "모델 회사 B", "chip"),
        (10.8, "작업 기록 DB의 비밀번호", "모든 농장의 기록", "green"),
        (3.6, "AWS의 넓은 역할", "AWS의 서버와 자료", "green"),
    )
    h = 5.8
    for y, key, place, color in rows:
        d.box(36, y, 28, h, P["purple"])
        d.text(50, y + h / 2, key, size=10.4)
        d.box(78, y, 20, h, P[color])
        d.text(88, y + h / 2, place, size=10.4)
        d.arrow(64.6, y + h / 2, 77.4, y + h / 2, color=P["orange"])

    for y, name, color in ((26.4, "농사 비서", "blue"), (11.6, "개발자의 시험", "gray")):
        d.box(2, y, 18, 6.6, P[color])
        d.text(11, y + 3.3, name, size=10.8)
        d.arrow(20.6, y + 3.3, 31.8, y + 3.3)


diagram("26-gateway-keys", draw, w=10.4, h=4.7, ymax=47)
