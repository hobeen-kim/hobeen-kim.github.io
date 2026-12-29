"""26장 1절: 노드 셋에서 못 가는 곳을 거르고, 남은 둘에 점수를 매겨 하나를 고른다 (light/dark PNG)."""
from _common import diagram

ROWS = [("saessak-control-plane", "앱을 받지 않는다", None),
        ("saessak-worker", "쌓인 요청 1000m", "남는 몫 62점"),
        ("saessak-worker2", "쌓인 요청 2000m", "남는 몫 37점")]


def draw(d):
    P = d.P
    d.box(1, 14.5, 15, 9, P["blue"])
    d.text(8.5, 19, "새 파드\n(요청 500m)", size=10)
    d.arrow(16.6, 19, 20.6, 19)
    for x, title in ((35, "거르기"), (64, "점수 매기기"), (90, "고르기")):
        d.text(x, 38, title, size=11.5)
    for i, (name, why, score) in enumerate(ROWS):
        y = 26.5 - i * 11.5
        out = score is None
        d.box(21.5, y, 27, 8.5, P["purple"] if out else P["chip"], ec=P["orange"] if out else None, lw=2.2 if out else 1.4)
        d.text(35, y + 4.25, f"{name}\n{why}", size=10)
        if out:
            d.text(52, y + 4.25, "여기서 빠진다", size=10, color=P["orange"], ha="left")
            continue
        best = i == 1
        d.arrow(49.1, y + 4.25, 53.4, y + 4.25)
        d.box(54.2, y, 20, 8.5, P["chip"], ec=P["accent"] if best else None, lw=2.4 if best else 1.4)
        d.text(64.2, y + 4.25, score, size=10)
        if best:
            d.arrow(74.8, y + 4.25, 79.4, y + 4.25)
            d.box(80.2, y, 19, 8.5, P["blue"], ec=P["accent"], lw=2.4)
            d.text(89.7, y + 4.25, "파드에 이\n노드를 적는다", size=10)


diagram("26-filter-score", draw, w=11, h=4.5, ymax=41)
