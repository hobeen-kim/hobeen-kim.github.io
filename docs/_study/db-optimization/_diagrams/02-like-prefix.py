"""2장: 정렬된 name 인덱스에서 LIKE 'Apple%'는 한 구간, LIKE '%Watch%'는 흩어진 항목이라 전체를 읽는다."""
from _common import diagram

NAMES = ["Acer Watch 15", "Apple Laptop 21", "Apple Phone 1", "Apple Watch 61",
         "Asus Phone 6", "Bose Watch 68", "Canon Laptop 29", "Dell Watch 64",
         "Google Phone 18", "LG Monitor 42", "Sony Watch 63", "Xiaomi Laptop 27"]


def column(d, x, title, mark, dim_unmarked, note, note_color):
    P = d.P
    d.text(x + 15.0, 47.0, title, size=10.5, weight="bold")
    for i, n in enumerate(NAMES):
        y = 42.0 - i * 3.3
        hit = mark(n)
        fc = P["green"] if hit else P["chip"]
        d.box(x, y - 1.35, 30.0, 2.7, fc, lw=0.8)
        d.text(x + 15.0, y, n, size=8.6,
               color=P["text"] if (hit or not dim_unmarked) else P["dim"])
    d.text(x + 15.0, 1.6, note, size=9.3, color=note_color, weight="bold")


def draw(d):
    P = d.P
    d.text(2.0, 24.0, "name 인덱스\n(글자 순서로\n정렬)", size=9.5, color=P["dim"], ha="left")

    # 앞이 정해진 LIKE
    x1 = 18.0
    column(d, x1, "name LIKE 'Apple%'", lambda n: n.startswith("Apple"), True,
           "한 구간만 읽는다 (range)", P["accent"])
    top = 42.0 - 1 * 3.3 + 1.6
    bot = 42.0 - 3 * 3.3 - 1.6
    d.ax.plot([x1 - 1.4, x1 - 1.4], [bot, top], color=P["accent"], lw=2.4)
    d.arrow(x1 - 4.5, top - 0.2, x1 - 1.8, top - 0.2, color=P["accent"], lw=1.6)

    # 앞이 와일드카드인 LIKE
    x2 = 62.0
    column(d, x2, "name LIKE '%Watch%'", lambda n: "Watch" in n, True,
           "처음부터 끝까지 확인 (ALL)", P["orange"])
    d.ax.plot([x2 + 31.6, x2 + 31.6], [42.0 + 1.6, 42.0 - 11 * 3.3 - 1.6],
              color=P["orange"], lw=2.4)
    d.arrow(x2 + 31.6, 42.0 - 11 * 3.3 - 1.0, x2 + 31.6, 42.0 - 11 * 3.3 - 2.6, color=P["orange"], lw=1.6)


diagram("02-like-prefix", draw, w=12, h=6.2, xmax=100, ymax=50)
