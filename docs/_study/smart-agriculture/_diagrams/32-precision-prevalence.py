"""32장 3절: 병든 잎의 비율에 따라 알림 가운데 진짜가 몇인지. 병든 잎의 95 %를 찾는 모델로 셈했다."""
import numpy as np

from _common import diagram


def precision(share, found=0.95, wrong=0.05):
    return share * found / (share * found + (1 - share) * wrong)


def draw(d):
    P = d.P
    ax = d.chart("찍은 잎 가운데 병든 잎의 비율(%)", "알림 가운데 진짜의 비율(%)", rect=(0.085, 0.145, 0.735, 0.83), xlim=(0, 52), ylim=(0, 109),
                 xticks=[0, 10, 20, 30, 40, 50], yticks=[0, 20, 40, 60, 80, 100], grid=True)
    s = np.linspace(0.0005, 0.52, 600)
    for wrong, color, name in ((0.01, "orange", "건강한 잎의\n1 %를 헛짚음"), (0.05, "accent", "건강한 잎의\n5 %를 헛짚음")):
        ax.plot(s * 100, precision(s, wrong=wrong) * 100, color=P[color], lw=2.6, zorder=3)
        y = precision(0.52, wrong=wrong) * 100
        ax.text(53.0, y + (2.6 if wrong == 0.01 else -7.4), name, color=P[color], fontsize=11.5, ha="left", va="center", linespacing=1.3, clip_on=False)
    for share, wrong, color, dx, dy, ha in ((0.02, 0.05, "accent", 1.5, -2.5, "left"), (0.10, 0.05, "accent", 1.4, -4.2, "left"), (0.50, 0.05, "accent", -0.4, -8.6, "center"),
                                            (0.02, 0.01, "orange", -0.6, 5.0, "right")):
        v = precision(share, wrong=wrong) * 100
        ax.plot([share * 100], [v], "o", ms=8, color=P[color], mec=P["bg"], mew=1.4, zorder=5)
        if ha == "right":                                       # 왼쪽 끝의 점은 이름을 오른쪽 위에 둔다
            ax.text(share * 100 + 1.4, v - 3.6, f"{v:.0f} %", color=P["text"], fontsize=11.5, ha="left", va="center")
        else:
            ax.text(share * 100 + dx, v + dy, f"{v:.0f} %", color=P["text"], fontsize=11.5, ha=ha, va="center")


if __name__ == "__main__":
    for share in (0.01, 0.02, 0.05, 0.10, 0.20, 0.50):
        print(f"{share:.0%}: 5 %면 {precision(share):.1%}, 1 %면 {precision(share, wrong=0.01):.1%}")
    diagram("32-precision-prevalence", draw, w=10.2, h=4.7)
