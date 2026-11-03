"""21장 그림: 분산 락의 만료 문제와 펜싱 토큰.
클라이언트 1이 락을 얻은 뒤 오래 멈춘 사이 락이 만료되고, 클라이언트 2가 새 락(토큰 34)을 얻는다.
저장소는 이미 본 가장 큰 토큰보다 작은 토큰(33)의 쓰기를 거부한다."""
from _common import diagram

LANES = [(40, "클라이언트 1"), (29, "락 서비스 (Redis)"), (18, "클라이언트 2"), (7, "저장소 (DB)")]


def label(d, x, y, s, color, size=10, ha="center"):
    d.ax.text(x, y, s, fontsize=size, color=color, ha=ha, va="center", zorder=7,
              bbox=dict(facecolor=d.P["bg"], edgecolor="none", pad=1.0))


def draw(d):
    P = d.P
    for y, name in LANES:
        d.box(1, y - 2.6, 15, 5.2, P["blue"] if "클라이언트" in name else P["green"])
        d.text(8.5, y, name, size=10)
        d.ax.plot([17, 98], [y, y], color=P["edge"], lw=1.0, ls=(0, (4, 3)), zorder=1)
    d.arrow(17, 46.5, 98, 46.5, color=P["dim"], lw=1.2)
    d.text(97.5, 48.2, "시간", size=9.5, color=P["dim"], ha="right")

    # 1. 클라이언트 1이 락을 얻는다 (토큰 33)
    d.arrow(19.5, 39.2, 22.5, 29.8, color=P["dim"], lw=1.5)
    d.arrow(23.5, 29.8, 26.5, 39.2, color=P["accent"], lw=1.8)
    label(d, 27.8, 34.5, "락 획득, 토큰 33", P["accent"], ha="left")

    # 2. 클라이언트 1이 오래 멈춘다
    d.box(29, 38.6, 51, 2.8, P["orange"], ec=P["orange"], lw=0, r=0.0, alpha=0.4)
    d.text(54.5, 43.2, "GC 등으로 멈춤 (락이 풀린 줄 모름)", size=10, color=P["orange"])

    # 3. 락 만료
    d.ax.plot([44, 44], [27.2, 30.8], color=P["orange"], lw=2.4, zorder=4)
    label(d, 44, 25.2, "TTL 만료로 락 해제", P["orange"], size=9.5)

    # 4. 클라이언트 2가 락을 얻는다 (토큰 34)
    d.arrow(51.5, 18.8, 54.5, 28.2, color=P["dim"], lw=1.5)
    d.arrow(55.5, 28.2, 58.5, 18.8, color=P["accent"], lw=1.8)
    label(d, 59.8, 23.3, "락 획득, 토큰 34", P["accent"], ha="left")

    # 5. 클라이언트 2가 토큰 34로 쓴다
    d.arrow(64, 17.2, 67, 8.6, color=P["accent"], lw=1.8)
    label(d, 66.6, 13.0, "쓰기 (토큰 34)", P["accent"], ha="left", size=9.5)
    d.box(62.5, 2.4, 14, 3.4, P["green"], lw=1.2)
    d.text(69.5, 4.1, "받음 (최대 34)", size=9.5)

    # 6. 깨어난 클라이언트 1이 토큰 33으로 쓴다 -> 거부
    d.arrow(81, 39, 88.5, 8.6, color=P["orange"], lw=1.8, ls="--")
    label(d, 87.6, 21.5, "쓰기 (토큰 33)", P["orange"], ha="left", size=9.5)
    d.box(81.5, 2.4, 16, 3.4, P["brown"], ec=P["orange"], lw=1.6)
    d.text(89.5, 4.1, "거부 (33 < 34)", size=9.5)


diagram("21-fencing-token", draw, w=12, h=5.4, xmax=100, ymax=50)
