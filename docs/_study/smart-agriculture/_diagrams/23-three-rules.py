"""23장 4절: 같은 밤을 세 가지 규칙으로 지킨 온실의 온도(모형으로 셈한 예시 자료).

본문 4절에 실은 모형과 같은 식이다. 23-fight.py와 23-outage.py가 이 파일의 함수를 가져다 쓴다.
"""
import numpy as np

from _common import diagram

FLOOR, COVER, AIR = 640, 1028, 1855      # 온실 한 동의 바닥[m2], 비닐[m2], 공기[m3]
U_DAY, U_NIGHT = 2.9, 1.2                # 비닐 두 겹, 밤에는 보온커튼까지 [W/m2/°C]
STORE = 30e3 * FLOOR                     # 1도 데우는 데 드는 열 [J/°C]
HEATER = 60e3                            # 난방기의 힘 [W]
LEAK, OPEN = 0.5, 30                     # 한 시간에 공기가 바뀌는 횟수: 틈새, 활짝 연 창
STEP = 10                                # 10초마다 한 번씩 셈한다


def weather(hour):
    outside = -1 + 6 * np.cos((hour - 14.5) / 24 * 2 * np.pi)
    sun = 550 * np.sin((hour - 7.5) / 10 * np.pi) if 7.5 < hour < 17.5 else 0
    return outside, sun


def on_off(t, heat, vent, heat_at, vent_at, band):
    if t < heat_at - band / 2: heat = 1
    if t > heat_at + band / 2: heat = 0
    if t > vent_at + band / 2: vent = 1
    if t < vent_at - band / 2: vent = 0
    return heat, vent


def proportional(t, heat, vent, heat_at, vent_at, band):
    return np.clip((heat_at - t) / 4 + 0.3, 0, 1), np.clip((t - vent_at) / 4 + 0.3, 0, 1)


def run(rule, heat_at=8, vent_at=25, band=1):
    inside = sensor = 8.0
    heat = target = vent = 0.0
    log = []
    for step in range(2 * 86400 // STEP):
        hour = step * STEP / 3600 % 24
        outside, sun = weather(hour)
        if step % 6 == 0:
            heat, want = rule(sensor, heat, target, heat_at, vent_at, band)
            if abs(want - target) >= 0.05 or want == 0:
                target = want
        vent += np.clip(target - vent, -STEP / 300, STEP / 300)
        leak = (U_DAY if sun else U_NIGHT) * COVER + (LEAK + OPEN * vent) * AIR / 3600 * 1206
        gain = 0.65 * 0.5 * sun * FLOOR + HEATER * heat
        inside += (gain - leak * (inside - outside)) / STORE * STEP
        sensor += (inside - sensor) / 120 * STEP
        if step * STEP >= 86400:
            log.append((hour, inside, heat, vent))
    return np.array(log)


def draw(d):
    P = d.P
    runs = [("켜고 끄기, 폭 0.2 °C", run(on_off, band=0.2), "accent"),
            ("켜고 끄기, 폭 2 °C", run(on_off, band=2), "orange"),
            ("비례", run(proportional), "violet")]
    ax = d.chart("", "온실 온도(°C)", rect=(0.07, 0.36, 0.76, 0.60), xlim=(0, 6), ylim=(6.4, 9.6),
                 xticks=range(7), yticks=(7, 8, 9))
    ax.set_xticklabels([])
    ax.axhline(8, color=P["dim"], lw=1.2, ls=(0, (4, 3)), zorder=1)
    for (name, log, color), y in zip(runs, (8.38, 9.22, 7.62)):
        night = log[log[:, 0] < 6]
        ax.plot(night[:, 0], night[:, 1], color=P[color], lw=2.2 if color != "violet" else 3.0, zorder=3)
        ax.text(6.08, y, name, color=P[color], fontsize=11.5, va="center", clip_on=False)
    ax.text(6.08, 8.0, "목표 8 °C", color=P["dim"], fontsize=10.5, va="center", clip_on=False)

    bx = d.chart("시각", "", rect=(0.07, 0.125, 0.76, 0.17), xlim=(0, 6), ylim=(0, 2), xticks=range(7), yticks=[])
    bx.set_xticklabels([f"{h}시" for h in range(7)])
    for (name, log, color), y in zip(runs[:2], (1.15, 0.2)):             # 난방기가 켜져 있던 시간
        night = log[log[:, 0] < 6]
        bx.fill_between(night[:, 0], y, y + 0.65, where=night[:, 2] > 0, step="post", color=P[color], lw=0, zorder=3)
        bx.text(6.08, y + 0.32, name.split(", ")[1], color=P[color], fontsize=11, va="center", clip_on=False)
    bx.text(0, 2.18, "난방기가 켜져 있던 때", color=P["dim"], fontsize=10.5, va="center", clip_on=False)
    ax.text(5.95, 6.55, "예시 자료(모형으로 셈한 값)", color=P["dim"], fontsize=10, ha="right", va="center")


if __name__ == "__main__":
    diagram("23-three-rules", draw, w=11, h=5.8)
