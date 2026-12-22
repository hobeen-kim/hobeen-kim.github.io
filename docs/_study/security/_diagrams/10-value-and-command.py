"""값을 문장에 이어 붙일 때와 따로 보낼 때, 데이터베이스가 읽는 것의 차이 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def strip(x, y, parts, h=4.2):
        for text, w, color, hot in parts:
            d.box(x, y, w, h, P[color], ec=P["orange"] if hot else None, lw=1.9 if hot else 1.1, r=0.012)
            d.text(x + w / 2, y + h / 2, text, size=10.6)
            x += w + 0.5
        return x

    # 이어 붙이면
    d.text(1.5, 37.4, "한 줄로 이어 붙이면", size=12, weight="bold", ha="left")
    d.text(1.5, 33.6, "보낸 것", size=10, color=P["dim"], ha="left")
    strip(13, 31.5, [("select id, name from farm where name = '", 45, "blue", False),
                     ("Minji's Farm", 17, "gray", False), ("'", 3, "blue", False)])
    d.text(1.5, 24.4, "읽은 것", size=10, color=P["dim"], ha="left")
    strip(13, 22.3, [("select id, name from farm where name = '", 45, "blue", False),
                     ("Minji", 7.4, "gray", False), ("'", 3, "blue", False), ("s Farm'", 11, "brown", True)])
    d.arrow(35.5, 31.0, 35.5, 27.2)
    d.text(83.5, 25.6, "값이 Minji에서 끝났다고 보고\n남은 글자를 명령으로 읽는다", size=10.2, ha="left")
    d.arrow(82.6, 24.4, 80.4, 24.4, color=P["orange"])

    d.ax.plot([1.5, 98.5], [18.6, 18.6], color=P["edge"], lw=1, ls=(0, (4, 4)))

    # 따로 보내면
    d.text(1.5, 15.4, "따로 보내면", size=12, weight="bold", ha="left")
    d.text(1.5, 11.2, "문장", size=10, color=P["dim"], ha="left")
    strip(13, 9.1, [("select id, name from farm where name = ", 45, "blue", False), (":name", 9, "chip", False)])
    d.text(1.5, 4.0, "값", size=10, color=P["dim"], ha="left")
    strip(13, 1.9, [("Minji's Farm", 17, "gray", False)])
    d.ax.plot([30.6, 63.0], [4.0, 4.0], color=P["accent"], lw=1.8, zorder=2)
    d.arrow(63.0, 4.0, 63.0, 8.8)
    d.text(83.5, 7.4, "문장은 이미 정해져 있고\n값은 빈칸에만 들어간다", size=10.2, ha="left")


diagram("10-value-and-command", draw, w=10.3, h=4.3, xmax=101, ymax=40)
