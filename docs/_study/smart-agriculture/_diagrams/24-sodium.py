"""24장 4절: 되돌려 쓰는 물에 쌓이는 나트륨. 한계에 닿으면 물을 비우고 새 지하수로 채운다.

한 동의 딸기가 하루에 마시는 물 832 L, 배지와 통을 도는 물 10,000 L(가정)로 셈했다.
딸기가 나트륨을 전혀 먹지 않는다고 보았으니 실제보다 빠르게 쌓이는 셈이다.
"""
from _common import diagram

LOOP, DRINK, LIMIT = 10_000, 832, 184          # [L], [L/일], 한계 [mg/L]
END = 130


def saw(raw):
    """raw: 지하수의 나트륨 [mg/L]. 톱니의 꼭짓점을 돌려준다."""
    days = (LIMIT - raw) / raw * LOOP / DRINK
    xs, ys, t = [0], [raw], 0
    while t + days < END:
        t += days
        xs += [t, t]
        ys += [LIMIT, raw]
    xs.append(END)
    ys.append(raw + raw * (END - t) * DRINK / LOOP)
    return xs, ys, days


def draw(d):
    P = d.P
    ax = d.chart("되돌려 쓰기 시작한 뒤 지난 날(일)", "물에 녹은 나트륨(mg/L)", rect=(0.085, 0.15, 0.79, 0.78),
                 xlim=(0, END), ylim=(0, 226), xticks=[0, 16, 30, 60, 99, 120], yticks=[0, 50, 100, 150, 200])
    ax.axhline(LIMIT, color=P["dim"], lw=1.3, ls=(0, (4, 3)), zorder=1)
    ax.text(END + 1.5, LIMIT, "한계 184", color=P["dim"], fontsize=10.5, va="center", clip_on=False)
    for raw, color, lw in ((80, "orange", 2.0), (20, "accent", 2.8)):
        xs, ys, days = saw(raw)
        ax.plot(xs, ys, color=P[color], lw=lw, zorder=3, solid_joinstyle="miter")
        print(raw, round(days, 1), "일")
    ax.text(9.0, 206, "지하수 80 mg/L: 16일마다 비운다", color=P["orange"], fontsize=11.5, ha="left", va="center")
    ax.text(34, 40, "지하수 20 mg/L: 99일 만에 비운다", color=P["accent"], fontsize=11.5, ha="left", va="center")


if __name__ == "__main__":
    diagram("24-sodium", draw, w=10.6, h=4.7)
