"""17장 1절: 콤바인의 선에 매단 통신 단말이 들은 말을 회사 서버를 거쳐 사무실까지 보내는 길."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, w, h, label, color):
        d.box(x, y, w, h, P[color])
        d.text(x + w / 2, y + h / 2, label, size=11)

    # 콤바인 안: 두 가닥 선에 매달린 것들
    d.box(1, 4, 41, 32, P["gray"])
    d.text(3, 33.4, "콤바인", size=11.5, color=P["dim"], ha="left")
    for y in (17.4, 18.6):
        ax.plot([3.5, 39.5], [y, y], color=P["accent"], lw=2.2, zorder=1)
    for x, label in ((3.5, "엔진"), (15.5, "계기판"), (27.5, "베고 터는\n장치")):
        node(x, 22.8, 11, 7.4, label, "brown")
        ax.plot([x + 5.5] * 2, [22.8, 18.6], color=P["accent"], lw=2.2, zorder=1)
    node(24.5, 5.8, 14, 7.6, "통신 단말", "blue")
    ax.plot([31.5] * 2, [17.4, 13.4], color=P["accent"], lw=2.2, zorder=1)
    d.text(23.3, 9.6, "신호가 없으면\n여기에 쌓는다", size=10, color=P["dim"], ha="right")

    # 밖으로 나가는 길
    node(50.5, 5.8, 12, 7.6, "휴대전화망", "gray")
    node(68, 5.8, 13, 7.6, "만든 회사의\n서버", "purple")
    node(86.5, 5.8, 12.5, 7.6, "사무실의\n화면", "gray")
    for a, b in ((38.5, 50.5), (62.5, 68), (81, 86.5)):
        d.arrow(a + 0.3, 9.6, b - 0.2, 9.6)
    d.text(74.5, 2.6, "잰 시각과 함께 쌓아 둔다", size=10, color=P["dim"])

    # 위성에서 제 자리를 안다
    node(50.5, 25, 12, 6.6, "위성", "gray")
    d.arrow(50.2, 26.4, 36.2, 14, ls="--", lw=1.6)
    d.text(47.6, 20.4, "내 자리", size=10, color=P["dim"], ha="left")


diagram("17-data-path", draw, w=11, h=4.1, ymax=37.5)
