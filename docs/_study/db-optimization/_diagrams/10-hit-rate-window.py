"""10장: 버퍼 풀 히트율, 서버 시작 이후 누적값 vs 최근 5분 비율 (예시 데이터).

가정: 서버가 이미 오래 떠 있어 논리 읽기 10억 번, 디스크 읽기 100만 번이 쌓여 있다(99.9%).
초당 논리 읽기 1만 번. 40분 전까지 디스크 읽기는 초당 10번(99.9%), 40분부터 초당 500번(95%).
"""
from _common import diagram

R0, D0 = 1_000_000_000, 1_000_000
REQ = 10_000


def disk_per_sec(t_min):
    return 10 if t_min < 40 else 500


def series():
    cum, win = [], []
    req, disk = R0, D0
    per_min = []                     # 분당 (요청, 디스크)
    for t in range(0, 61):
        if t > 0:
            r, dd = REQ * 60, disk_per_sec(t - 1) * 60
            req += r
            disk += dd
            per_min.append((r, dd))
        cum.append((t, 100 * (1 - disk / req)))
        last = per_min[-5:] if per_min else [(REQ * 60, 10 * 60)]
        rs = sum(x for x, _ in last)
        ds = sum(y for _, y in last)
        win.append((t, 100 * (1 - ds / rs)))
    return cum, win


def xp(t):
    return 10 + t * 1.2


def yp(v):
    return 6 + (v - 94) * 6


def draw(d):
    P = d.P
    ax = d.ax
    for v in (95, 97, 99, 100):
        ax.plot([xp(0), xp(60)], [yp(v), yp(v)], color=P["edge"], lw=0.6, alpha=0.5)
        d.text(xp(0) - 1.0, yp(v), f"{v}%", size=9, color=P["dim"], ha="right")
    for t in (0, 20, 40, 60):
        d.text(xp(t), 2.6, f"{t}분", size=9, color=P["dim"])
    ax.plot([xp(0), xp(60)], [4.4, 4.4], color=P["edge"], lw=1.0)

    cum, win = series()
    ax.plot([xp(t) for t, _ in win], [yp(v) for _, v in win], color=P["orange"], lw=2.4, zorder=3)
    ax.plot([xp(t) for t, _ in cum], [yp(v) for _, v in cum], color=P["accent"], lw=2.4, zorder=4)

    t_end, c_end = cum[-1]
    _, w_end = win[-1]
    d.text(xp(60) + 1.0, yp(c_end) - 0.2, f"누적값 (서버 시작 이후)\n{c_end:.2f}%", size=9.4,
           color=P["accent"], ha="left")
    d.text(xp(60) + 1.0, yp(w_end), f"최근 5분 비율\n{w_end:.1f}%", size=9.4, color=P["orange"], ha="left")

    ax.plot([xp(40), xp(40)], [4.4, 44], color=P["dim"], lw=1.0, ls=":")
    d.text(xp(40) - 0.8, 28, "40분: 디스크 읽기가\n초당 10번 → 500번", size=9.2, color=P["dim"], ha="right")


diagram("10-hit-rate-window", draw, w=12, h=5.4, xmax=100, ymax=45)
