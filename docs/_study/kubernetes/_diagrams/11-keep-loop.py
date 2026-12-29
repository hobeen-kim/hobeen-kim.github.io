"""11장 3절: 온도 조절기와 keep.sh는 적어 둔 것과 지금을 견주어 다르면 좁힌다 (light/dark PNG)."""
from _common import diagram

# 제목, 적어 둔 것, 지금 모습, 견준 결과로 하는 일
LOOPS = [
    (1.5, "온도 조절기", "맞춰 둔 온도\n24도", "지금 온도\n21도", "보일러를 켠다"),
    (52.5, "keep.sh", "적힌 수\n3", "떠 있는 수\n2", "하나 띄운다"),
]


def draw(d):
    P = d.P
    for x, title, want, have, action in LOOPS:
        d.box(x, 1.5, 46, 35.5, P["chip"])
        d.text(x + 23, 34, title, size=11.5)
        d.box(x + 2.5, 20.5, 14, 8.5, P["purple"])
        d.text(x + 9.5, 24.8, want, size=10.5)
        d.box(x + 2.5, 5, 14, 8.5, P["blue"])
        d.text(x + 9.5, 9.3, have, size=10.5)
        d.box(x + 23, 13.2, 8.5, 7, P["bg"])
        d.text(x + 27.3, 16.7, "견준다", size=10.5)
        d.box(x + 34.5, 13.2, 9.5, 7, P["bg"])
        d.text(x + 39.3, 16.7, action.replace(" ", "\n", 1), size=10.5)
        d.arrow(x + 16.9, 24, x + 23.4, 20.6)
        d.arrow(x + 16.9, 10, x + 23.4, 13)
        d.arrow(x + 31.9, 16.7, x + 34.2, 16.7)
        # 한 일이 지금 모습을 바꾸고, 다시 견준다
        d.path([(x + 39.3, 12.8), (x + 39.3, 7), (x + 17, 7)])
        d.text(x + 28.5, 4.6, "지금 모습이 바뀐다", size=9.5, color=P["dim"])


diagram("11-keep-loop", draw, w=11, h=4.3, ymax=38.5)
