"""CH44 3절 같은 크기로 나눈 /27 여덟과 크기를 달리한 VLSM (light/dark PNG)."""
from _common import diagram

# (쓰임, 크기, 프리픽스)
PARTS = [("센서 100대", 128, 25), ("카메라 50대", 64, 26), ("휴대폰 25대", 32, 27),
         ("관리 장비 10대", 16, 28), ("장비 사이 2대", 4, 30), ("남음", 12, None)]
LEFT, WIDTH = 2.0, 96.0
BAR_Y, BAR_H = 10.6, 9.6


def at(n):
    return LEFT + WIDTH * n / 256


def draw(d):
    P = d.P

    # 위: 같은 크기로 여덟
    d.text(LEFT, 42.4, "똑같이 여덟으로: 하나에 30대까지", size=12, ha="left")
    for k in range(8):
        d.box(at(k * 32) + 0.15, 31.6, WIDTH / 8 - 0.3, 7.4, P["chip"])
        d.text(at(k * 32 + 16), 35.3, "/27", size=12)

    # 아래: 큰 것부터 크기를 달리해
    d.text(LEFT, 26.4, "큰 것부터 크기를 달리해서(VLSM)", size=12, ha="left")
    start = 0
    for name, size, prefix in PARTS:
        x, w = at(start), WIDTH * size / 256
        mid = x + w / 2
        d.box(x + 0.12, BAR_Y, w - 0.24, BAR_H, P["blue"] if prefix else P["chip"], r=0.02)
        if size >= 32:
            d.text(mid, BAR_Y + 6.3, name, size=11.5)
            d.text(mid, BAR_Y + 2.7, f"/{prefix}", size=12, color=P["accent"])
        elif prefix == 28:
            d.text(mid, BAR_Y + BAR_H / 2, f"/{prefix}", size=11.5, color=P["accent"])
        if prefix:
            d.text(x if start else x + 0.2, BAR_Y + BAR_H + 1.9, f".{start}", size=10.5, color=P["dim"],
                   ha="center" if start else "left")
        start += size

    # 좁은 칸은 아래에서 이름을 붙인다
    for cx, tx, label in ((at(232), at(207), "관리 장비 10대"), (at(242), at(236), "장비 사이 2대\n/30"),
                          (at(250), at(254), "남음")):
        d.ax.plot([cx, cx, tx], [BAR_Y - 0.4, 7.6, 5.6], color=P["edge"], lw=1.1, zorder=2)
        d.text(tx, 4.4, label, size=10.5, va="top")


diagram("44-vlsm", draw, w=10.5, h=4.7, ymax=45)
