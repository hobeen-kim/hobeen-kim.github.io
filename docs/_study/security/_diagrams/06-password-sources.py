"""훔친 비밀번호가 오는 세 갈래와, 우리 쪽 기록에 남는 것 (light/dark PNG)."""
from _common import diagram

SOURCES = (
    ("다른 사이트에서\n샌 목록", "돌려 쓴\n비밀번호"),
    ("감염된 컴퓨터에\n저장돼 있던 것", "그대로 꺼낸\n비밀번호"),
    ("누구나 쓰는\n흔한 비밀번호", "찍어서 맞힌\n비밀번호"),
)


def draw(d):
    P = d.P
    h, gap, top = 6.4, 2.4, 25.6
    mid = top - 1.5 * h - gap
    for i, (src, how) in enumerate(SOURCES):
        y = top - h - i * (h + gap)
        cy = y + h / 2
        d.box(1.5, y, 24, h, P["brown"])
        d.text(13.5, cy, src, size=10.4)
        d.arrow(26, cy, 52.6, mid + (1 - i) * 2.2, color=P["orange"])
        d.text(35.6, cy + (1 - i) * -0.9 + (2.9 if i < 2 else -3.0) * (1 if i != 1 else 0.95), how, size=9.8, color=P["dim"])
    bh = 13
    d.box(53, mid - bh / 2, 19, bh, P["blue"])
    d.text(62.5, mid, "우리\n로그인 화면", size=11)
    d.arrow(72.5, mid, 79.5, mid, color=P["edge"])
    d.box(80, mid - 5.2, 18.5, 10.4, P["gray"])
    d.text(89.25, mid, "기록에는\n성공한 로그인\n한 줄", size=10.2)


diagram("06-password-sources", draw, w=9.6, h=2.75, ymax=27.5)
