"""CH65 1절 제어 평면을 장비마다 둘 때와 컨트롤러로 모을 때 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 왼쪽: 장비마다 제어와 데이터가 함께 있다
    d.text(20, 47.2, "장비마다 따로 정한다", size=12.5, weight="bold")
    for i in range(3):
        x = 1 + i * 13
        d.box(x, 11.4, 11.6, 24.6, P["chip"])
        d.text(x + 5.8, 33.0, "스위치", size=11, color=P["dim"])
        d.box(x + 1, 22.4, 9.6, 7.6, P["purple"])
        d.text(x + 5.8, 26.2, "제어", size=11.5)
        d.box(x + 1, 13.2, 9.6, 7.6, P["blue"])
        d.text(x + 5.8, 17.0, "데이터", size=11.5)
        if i < 2:
            d.arrow(x + 10.6, 26.2, x + 14.0, 26.2, style="<|-|>", lw=1.4)
    d.ax.plot([43.5, 43.5], [1.4, 45.0], color=P["edge"], lw=1.0, ls=":")

    # 오른쪽: SDN
    d.text(73, 47.2, "SDN: 한곳에서 정한다", size=12.5, weight="bold")
    d.box(47, 35.0, 52, 8.0, P["chip"])
    d.text(48.6, 39.0, "응용 평면", size=11.5, weight="bold", ha="left")
    for i, app in enumerate(["방화벽", "부하 분산", "관제"]):
        d.box(60 + i * 12.8, 36.2, 11.6, 5.6, P["gray"])
        d.text(65.8 + i * 12.8, 39.0, app, size=11)
    d.box(47, 18.4, 52, 8.0, P["purple"], ec=P["accent"], lw=2.4)
    d.text(48.6, 22.4, "제어 평면", size=11.5, weight="bold", ha="left")
    d.text(79, 22.4, "SDN 컨트롤러", size=12.5)
    d.box(47, 1.4, 52, 8.0, P["chip"])
    d.text(48.6, 5.4, "데이터 평면", size=11.5, weight="bold", ha="left")
    for i in range(3):
        d.box(60 + i * 12.8, 2.6, 11.6, 5.6, P["blue"])
        d.text(65.8 + i * 12.8, 5.4, "스위치", size=11)
    d.arrow(58, 34.6, 58, 26.8, style="<|-|>")
    d.text(60, 30.8, "노스바운드 인터페이스 (REST API)", size=11, ha="left")
    d.arrow(58, 18.0, 58, 9.8, style="<|-|>")
    d.text(60, 14.0, "사우스바운드 인터페이스 (OpenFlow)", size=11, ha="left")


diagram("65-sdn-planes", draw, w=11, h=5.2, ymax=50)
