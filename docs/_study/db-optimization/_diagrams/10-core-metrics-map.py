"""10장: 핵심 지표 다섯 개가 시스템의 어디를 재는지."""
from matplotlib.patches import Circle

from _common import diagram


def badge(d, x, y, n):
    P = d.P
    d.ax.add_patch(Circle((x, y), 1.25, facecolor=P["accent"], edgecolor="none", zorder=6))
    d.ax.text(x, y, str(n), fontsize=9, color=P["bg"], ha="center", va="center",
              fontweight="bold", zorder=7)


def draw(d):
    P = d.P
    # 사용자
    d.box(1, 21, 9.5, 8, P["purple"])
    d.text(5.75, 25, "사용자", size=10.5, weight="bold")
    d.arrow(10.7, 25, 13.8, 25, color=P["dim"])

    # 앱 서버와 커넥션 풀
    d.box(14, 12, 20, 26, P["gray"])
    d.text(24, 34.5, "앱 서버", size=11, weight="bold")
    d.box(16, 15, 16, 12, P["chip"])
    d.text(24, 24.2, "커넥션 풀", size=10)
    for i in range(5):
        d.box(17.2 + i * 2.95, 16.6, 2.3, 3.6, P["green"] if i < 4 else P["chip"])

    # 앱 → DB 쿼리와 응답
    d.arrow(34.2, 27.5, 56.8, 33, color=P["accent"], lw=1.8)
    d.arrow(56.8, 30.4, 34.2, 22.5, color=P["dim"], lw=1.4, ls="--")
    d.text(45.5, 32.6, "쿼리", size=9.3, color=P["accent"])
    d.text(45.5, 24.0, "응답", size=9.3, color=P["dim"])
    badge(d, 38, 41, 1)
    d.text(39.8, 41, "QPS: 초당 쿼리 수", size=9.5, ha="left")
    badge(d, 38, 13.5, 2)
    d.text(39.8, 13.5, "p99 지연:\n느린 1%의 경계", size=9.5, ha="left")

    # 프라이머리
    d.box(56, 6, 27, 38, P["blue"])
    d.text(69.5, 40.8, "프라이머리 DB", size=11, weight="bold")
    d.box(58.5, 30, 22, 7, P["chip"])
    d.text(69.5, 33.5, "연결 자리 (max_connections)", size=9.3)
    badge(d, 58.5, 47, 3)
    d.text(60.3, 47, "커넥션 사용률: 연결 수 ÷ 최대 연결 수", size=9.5, ha="left")
    d.box(58.5, 18.5, 22, 9, P["green"])
    d.text(70.5, 24.6, "버퍼 풀 (메모리)", size=10)
    d.text(70.5, 20.9, "히트율: 여기서 찾은 비율", size=8.8, color=P["dim"])
    badge(d, 58.5, 27.5, 4)
    d.box(58.5, 8, 22, 6, P["brown"])
    d.text(69.5, 11, "디스크", size=10)
    d.arrow(69.5, 18.3, 69.5, 14.3, color=P["orange"], lw=1.4)
    d.text(70.7, 16.3, "미스면 디스크로", size=8.5, color=P["orange"], ha="left")

    # 레플리카
    d.box(89, 15, 9.5, 16, P["gray"])
    d.text(93.75, 23, "레플리카", size=10.5, weight="bold")
    d.arrow(83.2, 23, 88.8, 23, color=P["violet"], lw=1.8)
    badge(d, 89.8, 34.5, 5)
    d.text(91.6, 34.5, "복제 지연", size=9.5, color=P["violet"], ha="left")


diagram("10-core-metrics-map", draw, w=12, h=6, xmax=100, ymax=50)
