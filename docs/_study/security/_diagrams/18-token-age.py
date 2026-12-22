"""가장 오래된 토큰의 나이와 로그가 남아 있던 기간: 새어 나간 때의 기록은 이미 없었다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    x0, x1, y0, y1 = 20.0, 97.0, 2017.0, 2026.2

    def X(year):
        return x0 + (year - y0) / (y1 - y0) * (x1 - x0)

    born, leak, used, log = 2017.79, 2023.62, 2025.88, 2024.88
    h = 5.2
    d.text(9.6, 14.6 + h / 2, "가장 오래된\n토큰의 나이", size=10.2)
    d.box(X(born), 14.6, X(used) - X(born), h, P["brown"], r=0.02)
    d.text((X(born) + X(leak)) / 2, 14.6 + h / 2, "2017년 10월에 나와 8년을 묵었다", size=10.2)
    d.text(9.6, 5.4 + h / 2, "회사에 로그가\n남은 기간", size=10.2)
    d.box(X(log), 5.4, X(used) - X(log), h, P["green"], r=0.02)
    d.text((X(log) + X(used)) / 2, 5.4 + h / 2, "1년", size=10.2)
    for x, label in ((leak, "토큰이 샌 때(추정)\n2023년 8월 무렵"), (used, "공격에 쓰인 때\n2025년 11월")):
        ax.plot([X(x), X(x)], [3.6, 22.6], color=P["orange"], lw=1.4, ls=(0, (4, 3)), zorder=6)
        d.text(X(x) - (0 if x == leak else 1.5), 25.4, label, size=10)
    ax.plot([x0, x1], [3.0, 3.0], color=P["edge"], lw=1.1)
    for yr in range(2017, 2027):
        ax.plot([X(yr), X(yr)], [2.6, 3.4], color=P["edge"], lw=1.1)
        if yr % 2:
            d.text(X(yr), 1.0, str(yr), size=9.2, color=P["dim"])


diagram("18-token-age", draw, w=10.4, h=2.9, ymax=28.5)
