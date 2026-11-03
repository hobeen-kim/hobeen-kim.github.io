"""5장 10절 JOIN 선택 흐름: 짝 없는 행을 남길지, 남긴다면 어느 쪽을 남길지 (light/dark PNG)."""
from _common import diagram


def node(d, x, y, w, h, s, fc, ec=None, size=10.5, weight="normal", sub=None):
    P = d.P
    d.box(x, y - h / 2, w, h, fc, ec=ec or P["edge"], lw=1.4)
    if sub:
        d.text(x + w / 2, y + 1.2, s, size=size, weight=weight)
        d.text(x + w / 2, y - 1.6, sub, size=8.8, color=P["dim"])
    else:
        d.text(x + w / 2, y, s, size=size, weight=weight)


def draw(d):
    P = d.P
    # 질문 상자
    node(d, 2, 21, 24, 8, "양쪽 모두에 일치하는\n행만 필요한가?", P["brown"], ec=P["orange"])
    node(d, 38, 21, 22, 8, "모든 행을 남길\n쪽은 어디인가?", P["brown"], ec=P["orange"])
    # 결과 상자
    node(d, 2, 5, 24, 5.6, "INNER JOIN", P["blue"], ec=P["accent"], size=11,
         weight="bold")
    node(d, 74, 28, 24, 5.6, "LEFT JOIN", P["blue"], ec=P["accent"], size=11,
         weight="bold")
    node(d, 74, 18.5, 24, 6.4, "RIGHT JOIN", P["blue"], ec=P["accent"], size=11,
         weight="bold", sub="순서를 바꾸면 LEFT JOIN")
    node(d, 74, 8.5, 24, 6.4, "FULL OUTER JOIN", P["blue"], ec=P["accent"],
         size=11, weight="bold", sub="MySQL은 UNION으로")

    # 화살표와 라벨
    d.arrow(14, 16.8, 14, 8.0)
    d.text(15.2, 12.4, "예", size=10, color=P["accent"], ha="left", weight="bold")
    d.arrow(26.4, 21, 37.6, 21)
    d.text(32, 22.6, "아니오", size=10, color=P["accent"], weight="bold")
    d.arrow(60.4, 23.0, 73.6, 28.0)
    d.text(65.0, 27.2, "왼쪽만", size=10, color=P["accent"], weight="bold")
    d.arrow(60.4, 20.4, 73.6, 18.5)
    d.text(67.0, 21.0, "오른쪽만", size=10, color=P["accent"], weight="bold")
    d.arrow(60.4, 18.0, 73.6, 8.5)
    d.text(64.0, 12.2, "양쪽 모두", size=10, color=P["accent"], weight="bold")


diagram("05-join-guide", draw, w=12.5, h=4.0, xmax=100, ymax=32)
