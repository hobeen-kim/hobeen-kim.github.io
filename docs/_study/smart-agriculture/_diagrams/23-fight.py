"""23장 4절: 난방을 18 °C에 둔 온실에서 환기의 목표 온도에 따라 달라지는 하루 난방량(모형으로 셈한 예시 자료)."""
from importlib import import_module

from _common import diagram

model = import_module("23-three-rules")
TARGETS = (18.5, 20, 22, 25)


def day(vent_at):                             # 하루 난방량[kWh], 난방기와 창이 함께 돈 시간
    log = model.run(model.proportional, heat_at=18, vent_at=vent_at)
    both = ((log[:, 2] > 0.02) & (log[:, 3] > 0.02)).sum() * model.STEP / 3600
    return log[:, 2].sum() * model.HEATER * model.STEP / 3.6e6, both


def draw(d):
    P = d.P
    result = [day(v) for v in TARGETS]
    least = min(kwh for kwh, _ in result)
    ax = d.chart("하루 난방량(kWh)", "", rect=(0.17, 0.15, 0.79, 0.82), xlim=(0, 800), ylim=(-0.6, 3.6),
                 xticks=range(0, 801, 200), yticks=[])
    for i, (target, (kwh, both)) in enumerate(zip(TARGETS, result)):
        y = 3 - i
        ax.barh(y, least, height=0.58, color=P["brown"], edgecolor=P["edge"], lw=1.2, zorder=3)
        if kwh - least > 1:
            ax.barh(y, kwh - least, left=least, height=0.58, color=P["orange"], edgecolor=P["edge"], lw=1.2, zorder=3)
        ax.text(-12, y, f"환기 목표 {target:g} °C", color=P["text"], fontsize=11.5, ha="right", va="center", clip_on=False)
        together = f"함께 돈 시간 {both:.1f}시간" if both >= 0.05 else "함께 돌지 않는다"
        ax.text(kwh + 10, y + 0.13, f"{kwh:.0f}", color=P["text"], fontsize=12.5, weight="bold", va="center")
        ax.text(kwh + 10, y - 0.17, together, color=P["dim"], fontsize=10, va="center")
    ax.text(790, -0.45, "예시 자료(모형으로 셈한 값)", color=P["dim"], fontsize=10, ha="right", va="center")


diagram("23-fight", draw, w=10.4, h=4.4)
