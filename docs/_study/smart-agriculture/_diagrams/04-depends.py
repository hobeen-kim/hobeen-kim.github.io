"""4장 3절: 무엇이 먼저 있어야 하나. 화살표의 왼쪽이 먼저다. 굵은 길은 비료 살포기에서 거꾸로 짚은 길.

색은 04-map.py와 같다. 회색은 사람이 하는 일, 굵은 테두리는 팸플릿 여덟 장이다.
"""
from _common import diagram, plt

COL = (9.7, 30.0, 50.3, 70.6, 90.6)
BW, BH = 16.2, 5.6
ROWS = {1: 49.8, 2: 40.4, 3: 31.0, 4: 20.6, 5: 12.2, 6: 3.8}
# 이름: (칸, 줄, 글, 색, 팸플릿인가)
BOXES = {
    "here": (0, 1, "내 위치 13, 14", "blue", 0), "steer": (1, 1, "자동조향 15", "brown", 1), "route": (2, 1, "길 짜기 28", "purple", 0),
    "alone": (3, 1, "자율주행 트랙터\n27, 29", "brown", 0),
    "maps": (1, 2, "흙 지도,\n수확량 지도 18", "blue", 0), "zone": (2, 2, "구역 나누기 18", "purple", 0),
    "rx": (3, 2, "처방 지도 19", "purple", 0), "spread": (4, 2, "양을 바꾸는\n살포기 19", "brown", 1),
    "book": (2, 3, "농장 장부 34", "purple", 1), "money": (3, 3, "돈의 셈 35", "bg", 0), "talk": (4, 3, "작업기 통신 16", "brown", 0),
    "soil": (0, 4, "흙에 묻는 센서 5", "blue", 1), "way": (1, 4, "보내는 길 7, 8", "blue", 0), "doubt": (2, 4, "값 거르기 9", "blue", 0),
    "water": (3, 4, "물의 셈 20", "purple", 0), "valve": (4, 4, "물 주는 밸브 21", "brown", 0),
    "sat": (0, 5, "위성 사진 11", "blue", 1), "leaf": (1, 5, "잎이 푸른 정도\n셈하기 10", "blue", 0), "go": (2, 5, "가서 보기", "gray", 0),
    "permit": (3, 5, "자격, 또는\n맡길 곳", "gray", 0), "drone": (4, 5, "약 치는 드론 35", "brown", 1),
    "air": (0, 6, "온실 센서 6", "blue", 0), "box": (1, 6, "온실 제어기 23", "brown", 1),
    "seen": (3, 6, "열매가 드러나게\n기르기", "gray", 0), "pick": (4, 6, "딸기 따는 로봇 31", "brown", 1),
}
PLAIN = [("here", "steer"), ("steer", "route"), ("route", "alone"), ("book", "money"), ("soil", "way"), ("way", "doubt"), ("doubt", "water"),
         ("water", "valve"), ("sat", "leaf"), ("leaf", "go"), ("permit", "drone"), ("air", "box"), ("seen", "pick")]
STRONG = [("maps", "zone"), ("zone", "rx"), ("rx", "spread")]


def draw(d):
    P, ax = d.P, d.ax
    where = {k: (COL[c], ROWS[r]) for k, (c, r, *_) in BOXES.items()}

    for k, (_, _, label, color, flyer) in BOXES.items():
        x, y = where[k]
        ax.add_patch(plt.Rectangle((x - BW / 2, y - BH / 2), BW, BH, facecolor=P[color], edgecolor=P["accent"] if flyer else P["edge"],
                                   lw=2.4 if flyer else 1.0, zorder=3))
        d.text(x, y - 0.1, label, size=10.5)
    for pairs, color, lw in ((PLAIN, P["dim"], 1.4), (STRONG, P["accent"], 3.0)):
        for a, b in pairs:
            (xa, y), (xb, _) = where[a], where[b]
            d.path([(xa + BW / 2 + 0.3, y), (xb - BW / 2 - 0.1, y)], color=color, lw=lw)
    x, y = where["here"]
    d.path([(x, y - BH / 2 - 0.3), (x, ROWS[2]), (COL[1] - BW / 2 - 0.1, ROWS[2])], lw=3.0)
    for a, b in (("book", "zone"), ("talk", "spread")):
        x = where[a][0]
        d.path([(x, where[a][1] + BH / 2 + 0.3), (x, where[b][1] - BH / 2 - 0.1)], lw=3.0)


diagram("04-depends", draw, w=11, h=5.9, xmax=100, ymax=53.6)
