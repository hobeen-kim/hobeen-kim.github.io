"""01장 1절: 같은 app.py가 노트북과 서버에서 서로 다른 것 위에 놓여 있다 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("코드", "app.py", "app.py", True),
    ("라이브러리", "pg8000", "없음", False),
    ("언어의 실행기", "파이썬 3.14", "파이썬 3.6", False),
    ("운영체제", "맥", "몇 해 전에 깐 리눅스", False),
]


def draw(d):
    P = d.P
    d.text(19, 42.6, "개발자의 노트북", size=11.5)
    d.text(81, 42.6, "소라의 서버", size=11.5)
    for i, (layer, left, right, same) in enumerate(ROWS):
        y = 31.2 - i * 9.8
        for x, name in ((3, left), (65, right)):
            differs = not same and x == 65
            d.box(x, y, 32, 8, P["blue"] if same else P["chip"],
                  ec=P["orange"] if differs else None, lw=2.4 if differs else 1.4)
            d.text(x + 16, y + 4, name, size=11)
        if same:
            d.arrow(35.6, y + 2.2, 64.4, y + 2.2)
            d.text(50, y + 5.6, "코드만 보냈다", size=10.5, color=P["accent"])
        else:
            d.text(50, y + 5.4, layer, size=10.5)
            d.text(50, y + 2.2, "다르다", size=10, color=P["orange"])


diagram("01-under-the-app", draw, w=10, h=4.5, ymax=45)
