"""4장 3절: 컬럼을 더하면 외부/개념 사상이, 인덱스를 만들면 개념/내부 사상이 받아 내어 위는 그대로다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram


def strip(d, x, y, cols, hot=None):
    P = d.P
    for name, w, fill in cols:
        cell(d, x, y, w, name, P[fill], size=9.5)
        if name == hot:
            d.ax.add_patch(Rectangle((x, y), w, ROW_H, fill=False, edgecolor=P["accent"], lw=2.6, zorder=6))
        x += w


def panel(d, x, title, concept, inside, hot, wall):
    P = d.P
    d.box(x, 1, 48.4, 40, P["chip"], lw=1.0)
    d.ax.patches[-1].set_zorder(0.1)
    d.text(x + 24.2, 37.6, title, size=11.5)
    for y, name, cols in ((28, "외부", [("name", 8, "blue"), ("region", 8, "blue")]), (16.5, "개념", concept), (5, "내부", inside)):
        d.text(x + 1.8, y + ROW_H / 2, name, size=10, ha="left")
        strip(d, x + 7, y, cols, hot)
    for i, (y, name) in enumerate(((25.4, "외부/개념 사상"), (13.9, "개념/내부 사상"))):
        stop = i == wall
        d.ax.plot([x + 1.8, x + 46.6], [y, y], color=P["accent"] if stop else P["edge"], lw=2.4 if stop else 1.0,
                  ls="-" if stop else (0, (2, 3)), zorder=1)
        d.ax.text(x + 46.6, y, name + ("이 받아 낸다" if stop else ""), fontsize=9.5, ha="right", va="center", zorder=6,
                  color=P["accent"] if stop else P["dim"], bbox=dict(boxstyle="square,pad=0.3", fc=P["chip"], ec="none"))
    for level, y in enumerate((28, 16.5)):
        if level <= wall:
            d.text(x + 46.6, y + ROW_H / 2, "그대로", size=9.5, ha="right", color=P["dim"])


def draw(d):
    member = [("id", 5, "blue"), ("name", 7, "blue"), ("region", 7.4, "blue"), ("…", 4, "blue")]
    added = [("id", 5, "blue"), ("name", 7, "blue"), ("memo", 7, "blue"), ("region", 7.4, "blue"), ("…", 4, "blue")]
    panel(d, 1, "memo 컬럼을 더했다", added, [("행", 9, "blue"), ("email 찾아보기", 14, "green")], "memo", 0)
    panel(d, 50.6, "인덱스를 만들었다", member,
          [("행", 9, "blue"), ("email 찾아보기", 14, "green"), ("region 찾아보기", 14.6, "green")], "region 찾아보기", 1)


diagram("04-independence", draw, w=10, h=4.2, xmax=100, ymax=42)
