"""35장 3절: 온실 제어기와 딸린 설비 3,210만 원을 누가 내나.

위: 스마트팜 ICT 융복합확산(2026년 시행지침서, 국비 25, 지방비 30, 융자 25, 자부담 20).
아래: 한 도의 간편형 스마트팜(2026년, 도비 21, 시군비 49, 자부담 30).
"""
from _common import diagram, plt

TOTAL = 3210
TOP = [("나라 25%", 25, "gray"), ("시도와 시군 30%", 30, "gray"), ("융자 25%\n갚을 돈", 25, "brown"), ("자부담 20%", 20, "blue")]
LOW = [("도 21%", 21, "gray"), ("시군 49%", 49, "gray"), ("자부담 30%", 30, "blue")]
X0, W = 17, 81


def draw(d):
    P = d.P
    for name, parts, y, mine in (("전국 사업", TOP, 27, 45), ("한 도의 사업", LOW, 8, 30)):
        d.text(X0 - 2, y + 4.5, name, size=12.5, ha="right")
        x = X0
        for label, pct, color in parts:
            w = W * pct / 100
            d.ax.add_patch(plt.Rectangle((x, y), w, 9, facecolor=P[color], edgecolor=P["edge"], lw=1.4))
            d.text(x + w / 2, y + 4.5, label, size=11.5)
            x += w
        lo = x - W * mine / 100
        d.ax.plot([lo + 0.3, lo + 0.3, x - 0.3, x - 0.3], [y - 0.9, y - 2.1, y - 2.1, y - 0.9], color=P["accent"], lw=2)
        d.text((lo + x) / 2, y - 4.2, f"민지네가 끝내 낼 돈 {TOTAL * mine / 100:,.1f}만 원".replace(".0만", "만"), size=12.5, color=P["accent"])


if __name__ == "__main__":
    diagram("35-subsidy-split", draw, w=10.2, h=3.9, ymax=39)
