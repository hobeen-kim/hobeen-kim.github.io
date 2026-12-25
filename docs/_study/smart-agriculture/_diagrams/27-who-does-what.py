"""27장 2절: 사람이 운전석에서 멀어질수록 기계가 맡는 일. 레벨은 국가표준 KS B 7951의 표를 따랐다."""
from _common import diagram

COLS = [("손으로 몰기", "레벨 0", "운전석"), ("자동조향", "레벨 1", "운전석"),
        ("타고 살피기", "레벨 3", "운전석"), ("떨어져 살피기", "레벨 4", "논둑, 온실")]
# 사 = 사람, 기 = 기계, 함 = 기계와 사람이 함께
ROWS = [("선 따라가기", "사함기기"), ("길 짜기와 작업기", "사사기기"), ("둘레 살피기", "사사함기"),
        ("탈이 났을 때 정하기", "사사사기"), ("어느 밭을 할지", "사사사사")]
X0, W, STEP = 25.5, 17.2, 18.6
TOP, H, ROW = 29.3, 5.4, 6.7


def draw(d):
    P = d.P
    for i, (name, level, seat) in enumerate(COLS):
        cx = X0 + i * STEP + W / 2
        d.text(cx, 48.0, name, size=12.5, weight="bold")
        d.text(cx, 44.8, level, size=10, color=P["dim"])
        d.text(cx, 39.9, seat, size=11, color=P["accent"], weight="bold")
    d.text(23.2, 39.9, "사람이 있는 곳", size=11, color=P["accent"], weight="bold", ha="right")
    d.ax.plot([2, 98.6], [37.0, 37.0], color=P["edge"], lw=1.0)

    for r, (label, who) in enumerate(ROWS):
        y = TOP - r * ROW
        d.text(23.2, y + H / 2, label, size=11.5, ha="right")
        for c, w in enumerate(who):
            x = X0 + c * STEP
            if w == "함":
                half = W / 2 - 0.35
                d.box(x, y, half, H, P["brown"])
                d.text(x + half / 2, y + H / 2, "기계", size=11)
                d.box(x + W - half, y, half, H, P["gray"])
                d.text(x + W - half / 2, y + H / 2, "사람", size=11)
                continue
            hot = r == 3 and w == "기"
            d.box(x, y, W, H, P["brown" if w == "기" else "gray"], ec=P["accent"] if hot else None, lw=2.6 if hot else 1.4)
            d.text(x + W / 2, y + H / 2, "기계" if w == "기" else "사람", size=11, weight="bold" if hot else "normal")


diagram("27-who-does-what", draw, w=11, h=5.2, xmax=100, ymax=50.4)
