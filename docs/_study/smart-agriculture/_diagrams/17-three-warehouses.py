"""17장 4절: 만든 회사마다 따로 쌓이는 자료와, 같은 꼴로 답하는 문을 지나 화면 하나로 모으는 길."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    rows = [("콤바인 두 대", "가 회사의 서버"), ("콤바인 한 대", "나 회사의 서버"), ("트랙터", "다 회사의 서버")]
    for i, (machine, server) in enumerate(rows):
        y = 26.6 - i * 12.2
        d.box(1, y, 16, 7.6, P["brown"])
        d.text(9, y + 3.8, machine, size=11.5)
        d.box(29, y, 20, 7.6, P["purple"])
        d.text(39, y + 3.8, server, size=11.5)
        d.box(52.4, y + 0.6, 6.2, 6.4, P["bg"], ec=P["accent"], lw=2.4)
        d.text(55.5, y + 3.8, "문", size=12, color=P["accent"])
        ax.plot([49.2, 52.2], [y + 3.8] * 2, color=P["accent"], lw=1.8, zorder=1)
        d.arrow(17.3, y + 3.8, 28.8, y + 3.8)
        d.arrow(80.2, 18.6 + (1 - i) * 2.4, 59.2, y + 3.8, color=P["dim"], ls="--", lw=1.4)
    d.box(80.6, 12.6, 18, 11.6, P["gray"])
    d.text(89.6, 18.4, "대행 업체의\n화면 하나", size=11.5)
    d.text(55.5, 37.6, "묻는 말과 답의 꼴이 같다", size=11.5, color=P["accent"])
    d.text(77, 31, "세 곳에 같은 말로 묻는다", size=10.5, color=P["dim"])


diagram("17-three-warehouses", draw, w=10, h=4.05, ymax=40.5)
