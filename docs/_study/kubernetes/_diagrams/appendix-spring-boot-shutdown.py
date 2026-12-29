"""부록 Spring Boot 4절: preStop 5초 뒤 스프링이 30초를 기다리면 SIGKILL이 먼저 오고, 20초면 스스로 끝난다 (light/dark PNG)."""
from _common import diagram

X0, X1 = 20, 90     # 0초와 30초의 자리


def sx(s):
    return X0 + (X1 - X0) * s / 30


def lane(d, y, title, wait, killed):
    P = d.P
    d.text(1.5, y + 3.7, title, size=11, ha="left")
    d.box(sx(0), y, sx(5) - sx(0), 7.4, P["green"])
    d.text((sx(0) + sx(5)) / 2, y + 3.7, "preStop\n5초", size=9.5)
    end = 30 if killed else 5 + wait
    d.box(sx(5) + 0.3, y, sx(end) - sx(5) - 0.3, 7.4, P["blue"], ec=P["orange"] if killed else None,
          lw=2.4 if killed else 1.4)
    d.text((sx(5) + sx(end)) / 2, y + 3.7, f"하던 요청을 {wait}초까지 기다린다", size=10.5)
    if killed:
        d.text(sx(30) + 1.2, y + 3.7, "137", size=11, color=P["orange"], ha="left")
    else:
        d.text(sx(end) + 1.2, y + 3.7, "143", size=11, color=P["accent"], ha="left")


def draw(d):
    P = d.P
    lane(d, 18, "기본값 30초", 30, True)
    lane(d, 6.5, "20초로", 20, False)
    d.ax.plot([sx(30)] * 2, [4.6, 28.6], color=P["orange"], lw=1.8, ls=(0, (5, 3)), zorder=8)
    d.text(sx(30), 30.8, "유예 시간 30초: SIGKILL", size=10, color=P["orange"])
    for s in (0, 5, 10, 15, 20, 25, 30):
        d.text(sx(s), 2.4, f"{s}초", size=9, color=P["dim"])


diagram("appendix-spring-boot-shutdown", draw, w=10.5, h=3.5, ymax=33)
