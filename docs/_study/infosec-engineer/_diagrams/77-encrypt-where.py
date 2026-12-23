"""CH77 4절 전화번호 하나가 앱에서 디스크까지 가는 동안 어디서 암호문이 되나 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 43
LEFT, COL = 17.0, 16.4
COLS = ["앱 서버", "통신 구간", "DB 엔진", "운영체제", "디스크"]
# (방식, 암호문이 되는 자리: 칸 단위)
ROWS = [("API", 1.0), ("플러그인", 2.45), ("TDE", 3.0), ("파일 암호화", 3.6)]
H, STEP = 6.0, 8.2


def draw(d):
    P = d.P
    right = LEFT + COL * len(COLS)
    top = 34.6
    for i, name in enumerate(COLS):
        d.text(LEFT + COL * (i + 0.5), 39.6, name, size=SIZE, weight="bold")
        if i:
            x = LEFT + COL * i
            d.ax.plot([x, x], [1.6, 41.6], color=P["edge"], lw=0.9, ls=(0, (4, 4)), zorder=1)
    for r, (name, at) in enumerate(ROWS):
        y = top - r * STEP - H + 1.2
        cut = LEFT + COL * at
        d.text(LEFT - 1.6, y + H / 2, name, size=SIZE, ha="right", weight="bold")
        d.box(LEFT + 0.4, y, cut - LEFT - 0.8, H, P["green"], r=0.01)
        d.box(cut + 0.4, y, right - cut - 0.8, H, P["blue"], r=0.01)
        d.text((LEFT + cut) / 2, y + H / 2, "평문", size=SIZE)
        d.text((cut + right) / 2, y + H / 2, "암호문", size=SIZE)
        d.ax.plot([cut, cut], [y - 0.7, y + H + 0.7], color=P["accent"], lw=3.4, zorder=6)


diagram("77-encrypt-where", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
