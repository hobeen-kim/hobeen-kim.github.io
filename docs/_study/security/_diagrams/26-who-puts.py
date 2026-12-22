"""모델이 읽는 글이 들어오는 길: 모델 회사의 학습은 볼 수 없고, 우리가 넣는 글은 손댈 수 있다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    d.text(2, 46.4, "우리가 볼 수 없는 길", size=11.2, weight="bold", ha="left")
    d.box(2, 36.4, 19, 6.8, P["chip"])
    d.text(11.5, 39.8, "인터넷의 글", size=10.6)
    d.box(32, 36.4, 25, 6.8, P["chip"])
    d.text(44.5, 39.8, "모델 회사의 학습", size=10.6)
    d.arrow(21.6, 39.8, 31.4, 39.8, color=P["dim"])
    d.arrow(57.6, 39.8, 67.4, 39.8, color=P["dim"])

    ax.plot([2, 62], [32.4, 32.4], color=P["edge"], lw=1, ls=(0, (4, 4)))
    d.text(2, 29.0, "우리가 넣는 길", size=11.2, weight="bold", ha="left")
    rows = (
        (19.2, "농장이 올린 글", "gray", "그 농장의 비서만 본다"),
        (10.4, "함께 보는 글", "gray", "소라가 읽고 허락한다"),
        (1.6, "더 가르칠 기록", "green", "날짜를 붙여 남긴다"),
    )
    h = 6.8
    for y, source, color, check in rows:
        d.box(2, y, 19, h, P[color])
        d.text(11.5, y + h / 2, source, size=10.6)
        d.arrow(21.6, y + h / 2, 31.4, y + h / 2)
        d.box(32, y, 25, h, P["bg"], ec=P["accent"], lw=1.7)
        d.text(44.5, y + h / 2, check, size=10.4)
        d.arrow(57.6, y + h / 2, 67.4, y + h / 2)

    d.box(68, 1.6, 11, 41.6, P["blue"])
    d.text(73.5, 22.4, "우리가\n쓰는\n모델", size=11)
    d.arrow(79.6, 22.4, 84.6, 22.4)
    d.box(85.2, 14.4, 13.4, 16, P["bg"], ec=P["accent"], lw=1.7)
    d.text(91.9, 22.4, "도구를\n좁히고\n사람이\n확인한다", size=10.4)


diagram("26-who-puts", draw, w=10.8, h=4.8, ymax=48)
