"""CH82 4절 직렬화된 바이트가 되살아나는 세 갈래 (light/dark PNG)."""
from _common import diagram

COLS = [("받은 바이트", 1, 21), ("필터", 25, 18), ("되살리기", 46, 25), ("형 확인", 74, 25)]
LANES = [
    ("장바구니", ["장바구니 객체", "없음", "값을 채운다", "맞다, 쓴다"], "gray", 3, False),
    ("다른 클래스", ["엉뚱한 객체", "없음", "그 클래스의\n코드가 돈다", "틀렸다, 이미 늦었다"], "brown", 2, True),
    ("필터를 두면", ["엉뚱한 객체", "목록에 없다,\n거절", None, None], "brown", 1, True),
]


def draw(d):
    P = d.P
    for name, x, w in COLS:
        d.text(x + w / 2, 40.4, name, size=12.5, color=P["dim"])
    for i, (_, cells, fc, stop, bad) in enumerate(LANES):
        y = 28 - i * 12.6
        for c, ((_, x, w), text) in enumerate(zip(COLS, cells)):
            if text is None:
                continue
            face = P[fc] if c == 0 else P["chip"]
            ec, lw = None, 1.3
            if i == 1 and c == 2:
                ec, lw, face = P["orange"], 2.6, P["brown"]
            if i == 2 and c == 1 or i == 0 and c == 3:
                ec, lw = P["accent"], 2.6
            d.box(x, y, w, 9, face, ec=ec, lw=lw)
            d.text(x + w / 2, y + 4.5, text, size=11.5)
            if c < 3 and cells[c + 1] is not None:
                nx = COLS[c + 1][1]
                d.arrow(x + w + 0.3, y + 4.5, nx - 0.3, y + 4.5, color=P["orange"] if bad else None, lw=1.6)


diagram("82-deserialize", draw, w=11.8, h=4.8, ymax=43)
