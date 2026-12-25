"""20장 3절: 두 주의 장부. 볕과 비는 기상청 전주 관측소의 2025년 8월 13~26일 기록이다.

콩이 하루에 쓰는 물은 본문의 간단한 셈(볕 여덟 시간 넘게 6, 네 시간 넘게 5, 그 아래 3 mm)을 쓴다.
"""
from _common import diagram

SUN = [5.3, 9.1, 9.0, 11.5, 10.5, 9.5, 9.3, 10.0, 9.1, 10.6, 10.2, 10.1, 8.9, 0.5]   # 일조시간
RAIN = [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2, 0, 70]                                    # 비 [mm]
FULL, LINE = 48.0, 24.0


def use(sun):
    return 6 if sun >= 8 else 5 if sun >= 4 else 3


def simulate(water):
    """(날, 남은 물)의 점과 (날, 댄 물)의 목록. water가 참이면 내일 24 아래로 내려갈 밤에 가득 채운다."""
    left, pts, given = FULL, [(12, FULL)], []
    for i, (sun, rain) in enumerate(zip(SUN, RAIN)):
        day = 13 + i
        if rain:
            left = min(left + rain, FULL)
            if rain > 10:
                pts += [(day - 0.62, pts[-1][1]), (day - 0.62, left)]
        need = use(sun)
        left -= need if left >= LINE else need * left / LINE      # 목마르면 덜 쓴다
        pts.append((day, left))
        if water and left - 6 < LINE and day < 26:
            given.append((day, FULL - left))
            left = FULL
            pts.append((day, left))
    return pts, given


def draw(d):
    P = d.P
    ax = d.chart("8월", "흙에 남은 물(mm)", rect=(0.075, 0.125, 0.80, 0.80), xlim=(12, 26), ylim=(0, 54),
                 xticks=range(12, 27, 2), yticks=[0, 24, 48])
    ax.set_xticklabels([f"{x}일" for x in range(12, 27, 2)])
    for y, name in ((FULL, "가득"), (LINE, "물 줄 때")):
        ax.axhline(y, color=P["dim"], lw=1.1, ls=(0, (4, 3)), zorder=1)
        ax.text(26.25, y, name, color=P["dim"], fontsize=10.5, va="center")
    wet, given = simulate(True)
    dry, _ = simulate(False)
    ax.plot(*zip(*dry), color=P["orange"], lw=2.4, zorder=3)
    ax.plot(*zip(*wet), color=P["accent"], lw=2.4, zorder=4)
    for day, mm in given:
        ax.text(day, 50.6, f"{mm:.0f} mm", color=P["accent"], fontsize=11, ha="center", va="center")
    ax.text(12.15, 50.6, "밤에 댄 물", color=P["accent"], fontsize=10.5, ha="left", va="center")
    ax.text(21.35, 43.2, "장부대로 댄 밭", color=P["accent"], fontsize=11.5, ha="left", va="center")
    ax.text(19.4, 13.6, "대지 않은 밭", color=P["orange"], fontsize=11.5, ha="left", va="center")
    ax.annotate("비 70 mm", (25.38, 30), (23.3, 19.5), color=P["text"], fontsize=11, ha="center", va="center",
                arrowprops=dict(arrowstyle="-|>", color=P["dim"], lw=1.4))


if __name__ == "__main__":
    for on in (True, False):
        print([(x, round(y, 1)) for x, y in simulate(on)[0]], simulate(on)[1])
    diagram("20-two-weeks", draw, w=11, h=4.9)
