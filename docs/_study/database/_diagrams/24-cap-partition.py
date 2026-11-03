"""24장: 네트워크 분할 중 노드 B가 읽기 요청을 받았을 때 CP와 AP의 응답 차이."""
from matplotlib.patches import Ellipse, Rectangle, FancyBboxPatch

from _common import diagram


def cylinder(d, x, y, w, h, fc, label, size=10.5):
    P = d.P
    eh = h * 0.24
    d.ax.add_patch(Ellipse((x + w / 2, y + eh / 2), w, eh, facecolor=fc,
                           edgecolor=P["edge"], lw=1.4, zorder=2))
    d.ax.add_patch(Rectangle((x, y + eh / 2), w, h - eh, facecolor=fc,
                             edgecolor="none", zorder=2))
    d.ax.plot([x, x], [y + eh / 2, y + h - eh / 2], color=P["edge"], lw=1.4, zorder=3)
    d.ax.plot([x + w, x + w], [y + eh / 2, y + h - eh / 2], color=P["edge"], lw=1.4, zorder=3)
    d.ax.add_patch(Ellipse((x + w / 2, y + h - eh / 2), w, eh, facecolor=fc,
                           edgecolor=P["edge"], lw=1.4, zorder=3))
    d.text(x + w / 2, y + (h - eh) / 2, label, size=size)


def group(d, x, y, w, h, label):
    P = d.P
    d.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=1.2",
                                  linewidth=1.3, edgecolor=P["edge"], facecolor="none",
                                  linestyle=(0, (4, 3)), zorder=1))
    d.text(x + 1.5, y + h - 2.3, label, size=10.5, weight="bold", ha="left")


def panel(d, x0, title, fc, answer, verdict):
    P = d.P
    group(d, x0, 1, 46, 45.5, title)
    # 사용자 1 → 노드 A (쓰기)
    d.box(x0 + 3, 35, 16, 5.5, P["gray"])
    d.text(x0 + 11, 37.75, "사용자 1", size=10)
    d.arrow(x0 + 11, 34.8, x0 + 11, 28.6)
    d.text(x0 + 12, 31.7, "x = 2 쓰기", size=9.5, color=P["dim"], ha="left")
    # 노드 A, B
    cylinder(d, x0 + 3, 17, 16, 11, fc, "노드 A\nx = 2", size=10)
    cylinder(d, x0 + 27, 17, 16, 11, fc, "노드 B\nx = 1", size=10)
    # 끊긴 연결
    d.ax.plot([x0 + 19.2, x0 + 26.8], [22, 22], color=P["edge"], lw=1.6,
              linestyle=(0, (3, 2)), zorder=2)
    cx, cy, r = x0 + 23, 22, 1.4
    d.ax.plot([cx - r, cx + r], [cy - r, cy + r], color=P["orange"], lw=2.6, zorder=4)
    d.ax.plot([cx - r, cx + r], [cy + r, cy - r], color=P["orange"], lw=2.6, zorder=4)
    d.text(x0 + 23, 26.2, "분할", size=9.5, color=P["orange"])
    # 사용자 2 → 노드 B (읽기), 응답
    d.box(x0 + 27, 35, 16, 5.5, P["gray"])
    d.text(x0 + 35, 37.75, "사용자 2", size=10)
    d.arrow(x0 + 32.5, 34.8, x0 + 32.5, 28.6)
    d.text(x0 + 31.5, 31.7, "x 읽기", size=9.5, color=P["dim"], ha="right")
    d.arrow(x0 + 37.5, 28.6, x0 + 37.5, 34.8, color=P["orange"])
    d.text(x0 + 38.5, 31.7, "응답", size=9.5, color=P["orange"], ha="left")
    # 노드 B의 응답 내용
    d.box(x0 + 3, 4, 40, 9, P["chip"])
    d.text(x0 + 23, 10.3, answer, size=10.5, weight="bold")
    d.text(x0 + 23, 6.4, verdict, size=9.5, color=P["dim"])


def draw(d):
    P = d.P
    panel(d, 2, "CP를 고르면", P["blue"],
          "노드 B의 응답: 오류(또는 대기)", "틀린 값은 주지 않는다: 일관성 지킴, 가용성 잃음")
    panel(d, 52, "AP를 고르면", P["green"],
          "노드 B의 응답: x = 1 (오래된 값)", "응답은 한다: 가용성 지킴, 일관성 잃음")


diagram("24-cap-partition", draw, w=13, h=6.2, ymax=47.69)
