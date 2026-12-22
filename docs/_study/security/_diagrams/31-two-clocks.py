"""CH33 1절 금요일 저녁 6시에 알았을 때 24시간과 72시간이 끝나는 때 (light/dark PNG)."""
from _common import diagram

X0, X1 = 24.0, 95.0  # 금 18시 ~ 월 18시


def pos(hour):
    return X0 + (X1 - X0) * hour / 72


def draw(d):
    P, ax = d.P, d.ax
    top, base = 25.6, 4.6
    # 하루 단위 눈금
    for hour, day in ((0, "금요일\n저녁 6시"), (24, "토요일\n저녁 6시"), (48, "일요일\n저녁 6시"), (72, "월요일\n저녁 6시")):
        x = pos(hour)
        ax.plot([x, x], [base, top - 2.6], color=P["edge"], lw=0.8, alpha=0.6, zorder=0)
        d.text(x, base - 2.2, day, size=9.6, color=P["dim"])

    def bar(y, hours, name, who, color):
        ax.barh(y, pos(hours) - X0, left=X0, height=3.8, color=P[color], edgecolor=P["edge"], lw=1.2, zorder=2)
        d.text(X0 - 1.6, y + 0.95, name, size=10.8, weight="bold", ha="right")
        d.text(X0 - 1.6, y - 1.15, who, size=9.2, color=P["dim"], ha="right")
        d.text((X0 + pos(hours)) / 2, y, f"{hours}시간", size=10.6)

    bar(18.6, 24, "침해사고 신고", "과기정통부 또는 KISA", "brown")
    bar(11.4, 72, "유출 신고와 알림", "개인정보위 또는 KISA, 이용자", "blue")
    # 월요일 아침 9시
    x = pos(63)
    ax.plot([x, x], [base + 0.6, 21.4], color=P["orange"], lw=2.0, ls=(0, (4, 2)), zorder=4)
    d.text(x, 23.6, "월요일 아침 9시 출근\n63시간째", size=9.8)


diagram("31-two-clocks", draw, w=11.4, h=3.2, ymax=27.4)
