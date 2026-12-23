"""CH60 3절 방화벽의 네 가지 구축 형태 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 62
W, STEP = 23.2, 24.9
NAMES = ["스크리닝 라우터", "듀얼 홈드 게이트웨이", "스크린드 호스트", "스크린드 서브넷"]


def draw(d):
    P = d.P

    def link(x, y1, y2):
        d.ax.plot([x, x], [y1, y2], color=P["dim"], lw=1.8, zorder=1)

    def guard(x, y, label, h=6.0, w=17.2):
        """막는 장치. 초록 테두리로 그린다."""
        d.box(x - w / 2, y, w, h, P["bg"], ec=P["accent"], lw=2.2)
        d.text(x, y + h / 2, label, size=SIZE)

    def host(x, y, label, color, h=5.4, w=17.2):
        d.box(x - w / 2, y, w, h, P[color])
        d.text(x, y + h / 2, label, size=SIZE)

    def zone(left, y, h, name):
        d.box(left, y, W, h, P["chip"])
        d.text(left + 3.0, y + h - 2.4, name, size=SIZE, color=P["dim"], ha="left")

    for i, name in enumerate(NAMES):
        left = 1.0 + i * STEP
        x = left + W / 2
        d.text(x, 59.4, name, size=SIZE + 1, weight="bold")
        d.box(left, 50.6, W, 5.8, P["gray"])
        d.text(x, 53.5, "인터넷", size=SIZE)
        if i == 0:
            link(x, 11.8, 50.4)
            guard(x, 28.0, "라우터\n(패킷 필터링)", h=8.0)
        elif i == 1:
            link(x, 11.8, 50.4)
            guard(x, 26.4, "베스천 호스트\n(카드 둘, 프록시)", h=11.2)
        elif i == 2:
            link(x, 44.6, 50.4)
            guard(x, 38.6, "라우터")
        else:
            link(x, 11.8, 50.4)
            guard(x, 41.6, "바깥 라우터")
            zone(left, 22.4, 16.4, "DMZ")
            guard(x, 29.2, "베스천 호스트", h=5.0)
            host(x, 23.4, "공개 서버", "blue", h=5.0)
            guard(x, 13.8, "안쪽 라우터")
        if i == 2:
            zone(left, 1.0, 34.0, "내부망")
            guard(x, 23.0, "베스천 호스트")
            d.arrow(x, 38.8, x, 28.8, lw=1.8)
            d.arrow(x, 23.2, x, 7.2, lw=1.8)
            side = left + W - 0.9
            d.ax.plot([x + 8.8, side, side], [41.6, 41.6, 4.7], color=P["orange"], lw=1.6, ls=(0, (4, 3)), zorder=4)
            d.path([(side, 4.7), (x + 8.7, 4.7)], color=P["orange"], lw=1.6)
            host(x, 2.0, "내부 PC와 서버", "gray")
        else:
            zone(left, 1.0, 10.8, "내부망")
            host(x, 2.0, "내부 PC와 서버", "gray")


diagram("60-architectures", draw, w=11.4, h=YMAX * 0.114, ymax=YMAX)
