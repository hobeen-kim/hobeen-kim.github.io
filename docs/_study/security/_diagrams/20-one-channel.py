"""데이터베이스에는 문장과 값의 길이 따로 있고, 모델에는 길이 하나뿐이다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def strip(x, y, parts, h=5.0):
        for text, w, color in parts:
            d.box(x, y, w, h, P[color], lw=1.1, r=0.012)
            d.text(x + w / 2, y + h / 2, text, size=10.8)
            x += w

    # 데이터베이스: 길이 둘
    d.text(1.5, 41.6, "데이터베이스에는 길이 둘이다", size=12, weight="bold", ha="left")
    strip(1.5, 32.6, [("where name = :name", 40, "blue")])
    strip(1.5, 25.0, [("Minji's Farm", 40, "gray")])
    d.arrow(42.4, 35.1, 65.4, 35.1)
    d.arrow(42.4, 27.5, 65.4, 27.5, color=P["dim"])
    d.text(54, 37.0, "문장", size=10, color=P["dim"])
    d.text(54, 29.4, "값", size=10, color=P["dim"])
    d.box(66, 24.2, 32.5, 14.2, P["bg"], lw=1.8)
    d.box(67.2, 32.2, 30.1, 5.2, P["blue"], lw=1.0)
    d.text(82.2, 34.8, "명령으로 읽는다", size=10.8)
    d.box(67.2, 25.2, 30.1, 5.2, P["gray"], lw=1.0)
    d.text(82.2, 27.8, "빈칸에만 넣는다", size=10.8)

    d.ax.plot([1.5, 98.5], [20.4, 20.4], color=P["edge"], lw=1, ls=(0, (4, 4)))

    # 모델: 길이 하나
    d.text(1.5, 16.6, "모델에는 길이 하나다", size=12, weight="bold", ha="left")
    strip(1.5, 5.6, [("시스템 지시", 15, "blue"), ("찾은 작업 기록", 18, "green"), ("물음", 9, "gray")])
    d.arrow(44.4, 8.1, 65.4, 8.1, color=P["orange"])
    d.text(54.6, 10.0, "모두 글", size=10, color=P["dim"])
    d.box(66, 3.4, 32.5, 9.4, P["brown"], ec=P["orange"], lw=2.0)
    d.text(82.2, 8.1, "이어질 글을 고르는 데\n모두 쓴다", size=10.8)


diagram("20-one-channel", draw, w=10.4, h=4.5, ymax=44)
