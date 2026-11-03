"""1장: 느린 쿼리가 커넥션을 모두 붙잡아 풀이 고갈되고, 새 요청이 기다리다 타임아웃되는 과정."""
from _common import diagram

X0, X1 = 16, 96          # 시간축 0초 ~ 10초
T = (X1 - X0) / 10.0     # 1초당 가로 길이


def tx(sec):
    return X0 + sec * T


def draw(d):
    P = d.P
    rows = [("커넥션 1", 40), ("커넥션 2", 34), ("커넥션 3", 28), ("커넥션 4", 22)]
    h = 4.0

    # 풀 테두리
    d.box(1.5, 19.2, 97, 27.2, P["chip"], ec=P["edge"], lw=1.0, r=0.02)
    d.text(3.0, 45.0, "커넥션 풀 (4개)", size=10, color=P["dim"], ha="left")

    # 느린 쿼리 시작 시각(초)과 길이
    slow = {0: 2.0, 1: 2.4, 2: 2.8, 3: 3.2}
    slow_len = 5.0

    for i, (label, y) in enumerate(rows):
        d.text(X0 - 1.0, y, label, size=10, ha="right")
        # 빠른 쿼리들 (느린 쿼리 전후)
        t = 0.15 + i * 0.12
        while t < slow[i] - 0.2:
            d.box(tx(t), y - h / 2, 0.22 * T, h, P["green"], lw=0.8)
            t += 0.45
        start = slow[i]
        d.box(tx(start), y - h / 2, slow_len * T, h, P["brown"], ec=P["orange"], lw=1.6)
        d.text(tx(start + slow_len / 2), y, "느린 쿼리 (5초)", size=9.5)
        t = start + slow_len + 0.2
        while t < 9.85:
            d.box(tx(t), y - h / 2, 0.22 * T, h, P["green"], lw=0.8)
            t += 0.45

    # 풀 고갈 구간 표시
    full_from, full_to = 3.2, 7.0
    d.ax.plot([tx(full_from), tx(full_from)], [18.4, 47.2], color=P["orange"], lw=1.2, ls="--", zorder=3)
    d.ax.plot([tx(full_to), tx(full_to)], [18.4, 47.2], color=P["orange"], lw=1.2, ls="--", zorder=3)
    d.text((tx(full_from) + tx(full_to)) / 2, 48.3, "빈 커넥션 0개 (풀 고갈)", size=10.5,
           color=P["orange"], weight="bold")

    # 대기 줄: 고갈 동안 들어온 요청은 한 줄에 하나씩, 기다리다 타임아웃
    d.text(X0 - 1.0, 12.0, "대기 중인 요청", size=10, ha="right")
    arrivals = [3.4, 3.8, 4.3, 4.8, 5.2]
    timeout = 1.6   # 그림용 대기 한도(실제 HikariCP 기본값은 30초)
    bar_h = 1.5
    for k, arrive in enumerate(arrivals):
        y0 = 15.6 - k * 1.95
        d.box(tx(arrive), y0, timeout * T, bar_h, P["gray"], ec=P["dim"], lw=0.9, r=0.01)
        d.ax.plot([tx(arrive + timeout)], [y0 + bar_h / 2], marker="x", markersize=10,
                  mew=2.4, color=P["orange"], zorder=6)
    d.text(tx(7.25), 12.0, "대기 한도 초과\n→ 타임아웃 오류", size=10, color=P["orange"], ha="left")

    # 시간축
    d.ax.plot([X0, X1], [5.5, 5.5], color=P["edge"], lw=1.2)
    for s in range(0, 11, 2):
        d.ax.plot([tx(s), tx(s)], [5.0, 6.0], color=P["edge"], lw=1.2)
        d.text(tx(s), 3.4, f"{s}초", size=9.5, color=P["dim"])

    # 범례 칩
    lx = 3.0
    d.box(lx, 0.6, 2.2, 1.6, P["green"], lw=0.8)
    d.text(lx + 3.0, 1.4, "빠른 쿼리", size=9, color=P["dim"], ha="left")
    d.box(lx + 13, 0.6, 2.2, 1.6, P["brown"], ec=P["orange"], lw=1.2)
    d.text(lx + 16.0, 1.4, "느린 쿼리", size=9, color=P["dim"], ha="left")
    d.box(lx + 26, 0.6, 2.2, 1.6, P["gray"], ec=P["dim"], lw=0.9)
    d.text(lx + 29.0, 1.4, "커넥션을 기다리는 요청", size=9, color=P["dim"], ha="left")


diagram("01-pool-exhaustion", draw, w=13, h=6.6, xmax=100, ymax=50)
