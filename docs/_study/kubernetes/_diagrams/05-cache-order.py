"""05장 4절: app.py 한 줄을 고쳤을 때 다시 하는 단계 (light/dark PNG)."""
from _common import diagram

GOOD = [("FROM, WORKDIR", 0), ("COPY requirements.txt", 0), ("RUN pip install", 0), ("COPY app.py", 1)]
SLOW = [("FROM, WORKDIR", 0), ("COPY . .", 1), ("RUN pip install", 2)]


def column(d, x, title, steps, total):
    P = d.P
    d.text(x + 21, 40.4, title, size=11.5)
    y = 31.4
    for name, state in steps:
        d.box(x, y, 26, 6, P["blue"] if state == 0 else P["brown"], ec=None if state == 0 else P["orange"],
              lw=1.4 if state == 0 else 2.2)
        d.text(x + 13, y + 3, name, size=10)
        d.text(x + 27.6, y + 3, ("캐시를 쓴다", "바뀐 파일을 넣는다", "다시 돌린다")[state], size=9.5, ha="left",
               color=P["dim"] if state == 0 else P["orange"])
        if y < 31.4:
            d.arrow(x + 13, y + 8.4, x + 13, y + 6.2, lw=1.4)
        y -= 8.6
    d.text(x + 21, 1.8, total, size=10.5, color=P["accent"] if len(steps) == 4 else P["orange"])


def draw(d):
    column(d, 3, "requirements.txt를 먼저", GOOD, "0.5초")
    column(d, 55, "폴더를 통째로 먼저", SLOW, "5.5초")


diagram("05-cache-order", draw, w=11, h=4.6, ymax=43)
