"""CH31 2절 끊지 않은 것이 통한 기간: 네 사고를 한 시간축에 놓는다 (light/dark PNG)."""
from datetime import date

from _common import diagram

X0, X1 = 27.0, 86.0
START, END = date(2017, 7, 1), date(2026, 1, 1)


def pos(day):
    return X0 + (X1 - X0) * (day - START).days / (END - START).days


# 이름, 무엇이 남아 있었나, 끊을 수 있던 날, 공격에 쓰이기 시작한 날, 끝난 날, 길이
ROWS = [
    ("롯데카드", "고치지 않은 취약점", date(2017, 10, 17), date(2025, 8, 14), date(2025, 8, 27), "7년 10개월"),
    ("KT", "잃어버린 기지국의 인증서", date(2020, 1, 15), date(2024, 10, 8), date(2025, 9, 5), "약 5년 8개월"),
    ("SK텔레콤", "서버에 적힌 비밀번호", date(2021, 8, 6), date(2021, 8, 6), date(2025, 4, 18), "3년 8개월"),
    ("쿠팡", "떠난 사람이 아는 서명키", date(2024, 12, 31), date(2025, 1, 25), date(2025, 11, 8), "적어도 312일"),
]


def draw(d):
    P, ax = d.P, d.ax
    top, pitch, h = 30.2, 6.9, 2.5
    base = top - 3 * pitch - h - 1.6
    for year in range(2018, 2027):
        x = pos(date(year, 1, 1))
        ax.plot([x, x], [base, top + 1.6], color=P["edge"], lw=0.7, alpha=0.45, zorder=0)
        if year % 2 == 0:
            d.text(x, base - 1.5, f"{year}년", size=9, color=P["dim"])
    for i, (name, what, cut, used, end, span) in enumerate(ROWS):
        y = top - h - i * pitch
        d.text(X0 - 2.0, y + h / 2 + 1.25, name, size=11, weight="bold", ha="right")
        d.text(X0 - 2.0, y + h / 2 - 1.35, what, size=9.6, color=P["dim"], ha="right")
        a, b, c = pos(cut), pos(used), pos(end)
        if b > a:
            ax.barh(y + h / 2, b - a, left=a, height=h, color=P["gray"], edgecolor=P["edge"], lw=1.0, zorder=2)
        ax.barh(y + h / 2, max(c - b, 0.8), left=max(b, a), height=h, color=P["brown"], edgecolor=P["orange"], lw=1.8, zorder=3)
        d.text(X1 + 1.8, y + h / 2, span, size=10.4, ha="left")
    # 범례: 두 칸
    y = top + 4.6
    ax.barh(y, 3.0, left=X0, height=1.7, color=P["gray"], edgecolor=P["edge"], lw=1.0)
    d.text(X0 + 4.0, y, "끊을 수 있었지만 남아 있던 동안", size=9.6, ha="left")
    ax.barh(y, 3.0, left=X0 + 33.0, height=1.7, color=P["brown"], edgecolor=P["orange"], lw=1.8)
    d.text(X0 + 37.0, y, "공격에 쓰인 동안", size=9.6, ha="left")


diagram("29-left-alive", draw, w=11.4, h=4.3, ymax=37.2)
