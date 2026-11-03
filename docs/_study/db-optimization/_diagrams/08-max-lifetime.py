"""CH8 4절 maxLifetime과 DB·네트워크 장비의 연결 제한 시간 비교 (light/dark PNG)."""
from _common import diagram


def bar(d, x1, x2, y, fc, label, color=None, ec=None):
    P = d.P
    d.box(x1, y - 2.2, x2 - x1, 4.4, P[fc], ec=ec, lw=1.2)
    d.text((x1 + x2) / 2, y, label, size=8.6, color=color)


def mark(d, x, y, label, color, above=True):
    P = d.P
    d.ax.plot([x, x], [y - 4.2, y + 4.2], color=color, lw=2.4, zorder=6)
    d.text(x, y + 6.3 if above else y - 6.3, label, size=8.4, color=color)


def draw(d):
    P = d.P
    ax = d.ax
    d.text(1, 33, "maxLifetime이\n제한보다 길 때", size=9.4, ha="left", weight="bold", color=P["orange"])
    bar(d, 20, 58, 33, "green", "커넥션 사용·유휴")
    bar(d, 58, 86, 33, "gray", "풀은 살아 있다고 믿음", color=P["dim"])
    bar(d, 86, 96, 33, "chip", "오류", color=P["orange"], ec=P["orange"])
    mark(d, 58, 33, "DB·방화벽이 연결을 끊음", P["orange"])
    mark(d, 86, 33, "앱이 빌려 감", P["orange"])

    d.text(1, 13, "maxLifetime이\n몇 초~몇 분 짧을 때", size=9.4, ha="left", weight="bold", color=P["accent"])
    bar(d, 20, 50, 13, "green", "커넥션 A")
    bar(d, 50, 96, 13, "green", "새 커넥션 B")
    mark(d, 50, 13, "maxLifetime: 풀이 A를 닫고 B를 만듦", P["accent"], above=False)
    ax.plot([58, 58], [16.5, 28], color=P["orange"], lw=1.0, ls=(0, (3, 3)), zorder=1)
    d.text(60, 21.5, "A는 이 시각 전에 이미 교체됨", size=8.2, color=P["dim"], ha="left")

    d.arrow(20, 1.6, 97, 1.6, color=P["dim"], lw=1.2)
    d.text(18, 1.6, "시간", size=8.4, color=P["dim"], ha="right")


diagram("08-max-lifetime", draw, w=12, h=4.8, xmax=100, ymax=40)
