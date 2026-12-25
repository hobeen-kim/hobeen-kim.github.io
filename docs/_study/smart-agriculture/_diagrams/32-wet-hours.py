"""32장 5절: 벼 잎도열병의 병이 드는 데 필요한 젖은 시간. 최우정 등(1987)의 네 값을 직선으로 이었다. 밤 다섯은 예시 자료."""
from _common import diagram

TEMP, HOURS = [18, 22, 26, 30], [22, 16, 10, 8]
NIGHTS = [("9일", 20, 10), ("10일", 22, 15), ("11일", 25, 6), ("12일", 24, 14), ("13일", 26, 12)]


def need(t):
    for t1, t2, h1, h2 in zip(TEMP, TEMP[1:], HOURS, HOURS[1:]):
        if t1 <= t <= t2:
            return h1 + (h2 - h1) * (t - t1) / (t2 - t1)


def draw(d):
    P = d.P
    ax = d.chart("잎이 젖어 있는 동안의 기온(°C)", "잎이 젖어 있던 시간", rect=(0.085, 0.145, 0.77, 0.825), xlim=(17.2, 30.4), ylim=(0, 25),
                 xticks=range(18, 31, 2), yticks=[0, 5, 10, 15, 20, 25], grid=True)
    ax.fill_between(TEMP, HOURS, 25, color=P["purple"], alpha=0.75, lw=0, zorder=1)      # 6장의 그림과 같은 색
    ax.plot(TEMP, HOURS, color=P["accent"], lw=2.6, zorder=3)
    ax.plot(TEMP, HOURS, "s", ms=7, color=P["accent"], mec=P["bg"], mew=1.2, zorder=4)
    ax.text(30.55, HOURS[-1], "병이 드는 데\n필요한 시간", color=P["accent"], fontsize=11.5, ha="left", va="center", linespacing=1.3, clip_on=False)
    for day, t, h in NIGHTS:
        over = h >= need(t)
        ax.plot([t], [h], "o", ms=11, color=P["orange" if over else "bg"], mec=P["orange" if over else "text"], mew=1.8, zorder=5)
        left = day == "10일"                    # 이 점의 오른쪽에는 선이 지나간다
        ax.text(t + (-0.28 if left else 0.28), h + (0.9 if over else -0.9), f"{day} 밤", color=P["text"], fontsize=11.5,
                ha="right" if left else "left", va="center", zorder=6)
    ax.text(17.45, 1.1, "밤 다섯은 예시 자료", color=P["dim"], fontsize=10, ha="left", va="center")


if __name__ == "__main__":
    for day, t, h in NIGHTS:
        print(f"{day} 밤: {t}도 {h}시간, 필요한 시간 {need(t):.1f}, {'넘음' if h >= need(t) else '모자람'}")
    diagram("32-wet-hours", draw, w=10.2, h=4.7)
