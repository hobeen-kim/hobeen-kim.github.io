"""18장 2절: 벤 벼가 센서까지 가는 12초를 고치지 않은 수확량 지도(예시 자료).

폭 2 m로 왔다 갔다 하며 100 m x 40 m 논을 벤다. 초속 1.2 m면 12초에 14.4 m를 가므로, 오른쪽으로 벤 줄은 값이
오른쪽으로, 왼쪽으로 벤 줄은 왼쪽으로 14 m씩 밀려 적힌다. 줄의 첫 14 m에는 아직 벼가 오지 않는다.
"""
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from _common import diagram, plt

W, H, PASS = 100, 40, 2                          # 논의 크기와 한 번에 베는 폭 [m]
LAG = 14                                         # 12초 x 초속 1.2 m = 14.4 m


def truth():
    x, y = np.meshgrid(np.arange(W) + 0.5, np.arange(0, H, PASS) + PASS / 2)
    old_stream = np.exp(-((x - (32 + 0.8 * y)) / 6.5) ** 2)       # 예전에 물길이 지나던 띠
    return 770 - 300 * old_stream + 12 * np.sin(x / 9) + 10 * np.cos(y / 7)


def recorded(t):
    out = np.full_like(t, np.nan)
    for i, row in enumerate(t):
        if i % 2 == 0:
            out[i, LAG:] = row[:-LAG]            # 오른쪽으로 벤 줄
        else:
            out[i, :-LAG] = row[LAG:]            # 왼쪽으로 벤 줄
    return out


def draw(d):
    P = d.P
    ramp = LinearSegmentedColormap.from_list("ramp", [P["chip"], P["green"], P["accent"]])
    ramp.set_bad(P["bg"])
    t = truth()
    for left, title, data in ((0.012, "논에 있던 그대로", t), (0.512, "12초를 고치지 않은 지도", recorded(t))):
        ax = d.fig.add_axes((left, 0.09, 0.476, 0.76))
        ax.imshow(data, cmap=ramp, vmin=430, vmax=800, extent=(0, W, H, 0), aspect="equal", interpolation="nearest", zorder=2)
        ax.add_patch(plt.Rectangle((0, 0), W, H, facecolor="none", edgecolor=P["edge"], lw=1.4, zorder=5, clip_on=False))
        ax.axis("off")
        ax.set_xlim(-0.5, W + 0.5)
        ax.set_ylim(H + 0.5, -0.5)
        ax.text(W / 2, -3, title, fontsize=12.5, color=P["text"], ha="center", va="bottom")
        if left > 0.5:
            for y, x0, x1 in ((1, 1.5, 12.5), (3, 98.5, 87.5)):
                ax.annotate("", (x1, y), (x0, y), arrowprops=dict(arrowstyle="-|>", color=P["orange"], lw=1.8), zorder=6)
            ax.text(W, H + 1.6, "청록빛이 셀수록 많이 난 자리. 예시 자료", fontsize=10.5, color=P["dim"], ha="right", va="top")
        else:
            ax.text(0, H + 1.6, "100 m x 40 m 논, 폭 2 m로 스무 줄", fontsize=10.5, color=P["dim"], ha="left", va="top")


if __name__ == "__main__":
    diagram("18-late-grain", draw, w=11, h=3.25)
