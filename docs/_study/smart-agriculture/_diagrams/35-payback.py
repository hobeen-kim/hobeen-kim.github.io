"""35장 1절: 같은 자동조향 장치가 무엇을 이득으로 치느냐에 따라 본전까지 걸리는 햇수.

폭 2.4 m, 시속 3.5 km, 포장 효율 0.75, 겹침 10%에서 3%로, 한 해 20.5 ha, 연료 한 시간에 10 L(가정).
사람의 한 시간 23,995원(2025년산 쌀 생산비), 면세 경유 1,394원(2026-12-01), 장치 920만 원과 그 절반.
띠는 농업기계의 내용연수: 따로 정하지 않은 기계 5년, 트랙터 8년.
"""
from _common import diagram

HOUR = lambda lap: 10 / (2.4 * (1 - lap) * 3.5 * 0.75)      # 1 ha를 가는 시간
SAVE = (HOUR(0.10) - HOUR(0.03)) * 20.5 * (23_995 + 10 * 1_394)
SOY, INCOME = 15_186_345, 35_929_455                        # 콩 매출, 벼와 콩의 소득 [원]
ROWS = [("겹침이 줄어드는 것만", SAVE), ("콩이 2% 더 나오는 것까지", SAVE + SOY * 0.02),
        ("소득이 8.1% 는다고 치면", INCOME * 0.081)]


def label(years):
    return f"{years:.1f}년" if years < 10 else f"{years:.0f}년"


def draw(d):
    P = d.P
    ax = d.chart("본전까지 걸리는 햇수(년)", "", rect=(0.225, 0.145, 0.755, 0.835), xlim=(0, 101), ylim=(-0.62, 2.62),
                 xticks=[0, 20, 40, 60, 80, 100], yticks=[])
    ax.axvspan(5, 8, color=P["violet"], alpha=0.30, zorder=0, lw=0)
    for i, (name, gain) in enumerate(ROWS):
        y = 2 - i
        for paid, dy, color in ((4.6e6, 0.19, "accent"), (9.2e6, -0.19, "orange")):
            years = paid / gain
            ax.barh(y + dy, years, height=0.34, color=P[color], zorder=3)
            ax.text(max(years, 8 if years < 8 else 0) + 0.9, y + dy, label(years), fontsize=12, color=P["text"], va="center", zorder=5)
        ax.text(-1.4, y, name, fontsize=12, color=P["text"], ha="right", va="center", clip_on=False)
    ax.text(48, 1.19, "절반인 460만 원만 냈을 때", fontsize=12.5, color=P["accent"], va="center")
    ax.text(48, 0.81, "920만 원을 다 냈을 때", fontsize=12.5, color=P["orange"], va="center")
    ax.text(17.5, 0.0, "세로띠: 기계가 버틴다고 보는 5~8년", fontsize=11, color=P["violet"], va="center")
    print([(n, round(g), round(4.6e6 / g, 1), round(9.2e6 / g, 1)) for n, g in ROWS])


if __name__ == "__main__":
    diagram("35-payback", draw, w=10.4, h=4.4)
