"""CH4 1절 공격자가 쥔 것: 받아 적기만 하는 공격 둘과 골라 넣는 공격 둘 (light/dark PNG)."""
from _common import diagram

W, YMAX = 10, 51
PUT, BOX, GET = 34.5, 57, 84       # 골라 넣는 것, 장치, 얻는 것의 가운데
ROW_H = 10.6

# (이름, 줄임말, 골라 넣는 것, 장치, 얻는 것)
ROWS = [
    ("암호문 단독 공격", "COA", None, None, ["암호문"]),
    ("기지 평문 공격", "KPA", None, None, ["평문", "암호문"]),
    ("선택 평문 공격", "CPA", "고른 평문", "암호화", ["암호문"]),
    ("선택 암호문 공격", "CCA", "고른 암호문", "복호화", ["평문"]),
]


def draw(d):
    P, ax = d.P, d.ax

    def node(cx, cy, label, w, color, ec=None, lw=1.4):
        d.box(cx - w / 2, cy - 3, w, 6, P[color], ec=ec, lw=lw)
        d.text(cx, cy, label, size=11)

    for x, head in ((PUT, "골라 넣는 것"), (BOX, "장치"), (GET, "공격자가 얻는 것")):
        d.text(x, 47.6, head, size=11, color=P["dim"])
    for i, (name, short, put, device, got) in enumerate(ROWS):
        cy = 38.6 - i * ROW_H
        ax.plot([1, 99], [cy + ROW_H / 2] * 2, color=P["edge"], lw=0.8, alpha=0.6, zorder=0)
        d.text(1.6, cy + 1.6, name, size=11.5, ha="left", weight="bold")
        d.text(1.6, cy - 1.8, short, size=10.5, ha="left", color=P["dim"])
        if put:
            plain = "평문" in put
            node(PUT, cy, put, 15, "green" if plain else "blue", ec=P["orange"], lw=2.4)
            node(BOX, cy, device, 11, "purple")
            d.arrow(PUT + 7.8, cy, BOX - 5.7, cy, color=P["orange"])
            d.arrow(BOX + 5.8, cy, GET - 7, cy)
        else:
            d.text(PUT, cy, "없음", size=10.5, color=P["dim"])
        wide = 13 if len(got) == 1 else 11
        for k, label in enumerate(got):
            cx = GET + (k - (len(got) - 1) / 2) * (wide + 1)
            node(cx, cy, label, wide, "green" if label == "평문" else "blue")


diagram("04-attack-models", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
