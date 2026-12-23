"""CH86 2절 대책마다 한 해에 나가는 돈: 남는 연간예상손실과 대책 비용 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 38
LEFT, UNIT = 21.0, 0.0467  # 1만 원의 폭
BASE = 1500
ROWS = [  # (이름, 남는 ALE, 대책 비용)
    ("대책 없음", 1500, 0),
    ("가: 떨어진 백업", 250, 400),
    ("나: 보안 제품", 600, 700),
    ("가와 나 모두", 100, 1100),
]


def draw(d):
    P = d.P
    end = LEFT + BASE * UNIT
    d.ax.plot([end, end], [2.2, 33.4], color=P["dim"], lw=1.2, ls=(0, (4, 4)), zorder=1)
    d.box(LEFT, 34.6, 2.4, 2.0, P["brown"], ec=P["orange"], r=0.01)
    d.text(LEFT + 3.4, 35.6, "남는 연간예상손실", size=SIZE - 1, ha="left")
    d.box(LEFT + 23, 34.6, 2.4, 2.0, P["blue"], r=0.01)
    d.text(LEFT + 26.4, 35.6, "대책의 연간 비용", size=SIZE - 1, ha="left")
    d.text(98.5, 35.6, "단위: 만 원", size=SIZE - 1, color=P["dim"], ha="right")

    for i, (name, loss, cost) in enumerate(ROWS):
        y = 26.4 - i * 7.8
        d.text(LEFT - 1.4, y + 2.8, name, size=SIZE, ha="right")
        w = loss * UNIT
        d.box(LEFT, y, w, 5.6, P["brown"], ec=P["orange"], r=0.01)
        d.text(LEFT + w / 2, y + 2.8, f"{loss:,}", size=SIZE if w > 6 else SIZE - 1)
        if cost:
            d.box(LEFT + w, y, cost * UNIT, 5.6, P["blue"], r=0.01)
            d.text(LEFT + w + cost * UNIT / 2, y + 2.8, f"{cost:,}", size=SIZE)
            total = LEFT + w + cost * UNIT
            gain = BASE - loss - cost
            d.arrow(end - 0.2, y + 2.8, total + 0.5, y + 2.8, style="<|-|>", lw=1.6)
            if end - total > 14:
                d.ax.text((end + total) / 2, y + 2.8, f"효과 {gain:,}", fontsize=SIZE, color=P["accent"], ha="center",
                          va="center", zorder=6, bbox=dict(boxstyle="square,pad=0.2", fc=P["bg"], ec="none"))
            else:
                d.text(end + 1.2, y + 2.8, f"효과 {gain:,}", size=SIZE, color=P["accent"], ha="left")


diagram("86-ale-compare", draw, w=10.4, h=YMAX * 0.108, ymax=YMAX)
