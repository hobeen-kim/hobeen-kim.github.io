"""8장 4절: 풍속을 1초마다 잰 값과 10분마다 줄인 평균, 최고(예시 자료)."""
import numpy as np

from _common import diagram

N, BLOCK = 3600, 600                                        # 한 시간의 초, 10분


def wind():
    rng = np.random.default_rng(12)
    slow = np.interp(np.arange(N), np.linspace(0, N, 13), rng.normal(0, 0.55, 13))     # 천천히 바뀌는 바람
    fast = np.zeros(N)
    for i in range(1, N):                                   # 몇 초씩 이어지는 출렁임
        fast[i] = 0.86 * fast[i - 1] + rng.normal(0, 0.36)
    v = 3.6 + slow + fast
    t = np.arange(N)
    v += 9.6 * np.exp(-((t - 2585) / 5.0) ** 2) + 3.0 * np.exp(-((t - 2602) / 7.0) ** 2)  # 43분의 돌풍
    return np.clip(v, 0.2, None)


def summary(v):
    b = v.reshape(-1, BLOCK)
    return b.mean(axis=1), b.max(axis=1), b.argmax(axis=1)


def draw(d):
    P = d.P
    v = wind()
    mean, top, at = summary(v)
    ax = d.chart("새벽 1시부터 지난 시간(분)", "풍속(m/s)", rect=(0.07, 0.15, 0.80, 0.78), xlim=(0, 60), ylim=(0, 15),
                 xticks=range(0, 61, 10), yticks=[0, 5, 10, 15])
    ax.plot(np.arange(N) / 60, v, color=P["dim"], lw=0.7, alpha=0.75, zorder=2)
    for i in range(6):
        ax.plot([i * 10, i * 10 + 10], [mean[i]] * 2, color=P["accent"], lw=3.2, solid_capstyle="butt", zorder=4)
        ax.plot(i * 10 + at[i] / 60, top[i], "o", ms=7, color=P["orange"], zorder=5)
    ax.text(43.9, top[4] + 0.15, f"{top[4]:.1f}", fontsize=12, color=P["orange"], ha="left", va="center")
    ax.text(60.8, mean[5], "10분 평균", fontsize=11.5, color=P["accent"], ha="left", va="center")
    ax.text(60.8, top[5] + 0.3, "10분 최고", fontsize=11.5, color=P["orange"], ha="left", va="center")
    ax.text(60.8, 1.1, "1초마다\n잰 값", fontsize=10.5, color=P["dim"], ha="left", va="center")
    ax.text(0.6, 14.3, "예시 자료", fontsize=10.5, color=P["dim"], ha="left", va="center")


if __name__ == "__main__":
    m, t, a = summary(wind())
    print("평균", m.round(1), "최고", t.round(1), "그때(분)", (np.arange(6) * 10 + a / 60).round(1))
    diagram("08-gust", draw, w=11, h=4.6)
