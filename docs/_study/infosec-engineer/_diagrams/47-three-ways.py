"""CH47 1절 본사 라우터 R1에서 뻗은 세 길. 주소는 본문의 show ip route와 같다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5


def draw(d):
    P = d.P

    def node(x, y, w, h, lines, fc, ec=None, lw=1.4):
        d.box(x, y, w, h, fc, ec=ec, lw=lw)
        step = 3.3
        top = y + h / 2 + step * (len(lines) - 1) / 2
        for i, (s, color) in enumerate(lines):
            d.text(x + w / 2, top - i * step, s, size=SIZE, color=color or P["text"])

    # 가운데: 본사 라우터. 상자 안쪽 가장자리에 인터페이스 이름을 적는다
    d.box(38, 25, 24, 14, P["bg"], ec=P["accent"], lw=2.2)
    d.text(50, 35.8, "본사 라우터 R1", size=SIZE + 0.5)
    d.text(39.4, 32, "Gi0/0", size=SIZE - 1, color=P["dim"], ha="left")
    d.text(60.6, 32, "Gi0/1", size=SIZE - 1, color=P["dim"], ha="right")
    d.text(50, 27.2, "Gi0/2", size=SIZE - 1, color=P["dim"])

    node(1, 25, 18, 14, [("통신사 라우터", None), ("198.51.100.1", None), ("(인터넷)", P["dim"])], P["chip"])
    node(81, 25, 18, 14, [("방화벽", None), ("203.0.113.2", None), ("(본사의 네 구역)", P["dim"])], P["bg"], ec=P["accent"])
    node(38, 1.4, 24, 9.4, [("출하장 라우터", None), ("10.0.50.2", None)], P["bg"])
    node(72, 1.4, 20, 9.4, [("출하장의 PC", None), ("192.168.50.21", None)], P["gray"])
    d.ax.plot([62.4, 71.6], [6.1, 6.1], color=P["dim"], lw=1.6, zorder=1)

    # 세 길: 라우팅 테이블의 via 세 줄
    d.arrow(37.6, 32, 19.6, 32)
    d.arrow(62.4, 32, 80.4, 32)
    d.arrow(50, 24.6, 50, 11.4)
    d.text(28.4, 34.6, "0.0.0.0/0", size=SIZE, color=P["accent"])
    d.text(28.4, 29.4, "나머지 모두", size=SIZE - 1, color=P["dim"])
    d.text(71.2, 34.6, "192.168.0.0/16", size=SIZE, color=P["accent"])
    d.text(71.2, 29.4, "192.168로 시작", size=SIZE - 1, color=P["dim"])
    d.text(51.6, 19.6, "192.168.50.0/24", size=SIZE, color=P["accent"], ha="left")
    d.text(51.6, 16.4, "192.168.50으로 시작", size=SIZE - 1, color=P["dim"], ha="left")


diagram("47-three-ways", draw, w=10.4, h=4.2, ymax=40.4)
