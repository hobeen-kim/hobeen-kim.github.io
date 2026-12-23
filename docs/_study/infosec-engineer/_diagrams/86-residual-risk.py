"""CH86 5절 위험 아홉 가지가 대책을 세우기 전과 뒤에 놓이는 점수 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 48
SCORES = [5, 6, 7, 8, 9]
LEFT, CW = 13.0, 17.0
BEFORE = {5: ["R-09"], 6: ["R-08"], 7: ["R-03", "R-05", "R-06", "R-07"], 8: ["R-02", "R-04"], 9: ["R-01"]}
AFTER = {5: ["R-06", "R-07", "R-09"], 6: ["R-01", "R-02", "R-03", "R-04", "R-05", "R-08"], 7: [], 8: [], 9: []}
PW, PH = 7.2, 4.0


def draw(d):
    P = d.P

    def cx(score):
        return LEFT + (score - 5) * CW + CW / 2

    line = LEFT + 2 * CW
    d.text(LEFT + CW, 45.4, "받아들인다", size=SIZE, color=P["accent"], weight="bold")
    d.text(line + 1.5 * CW, 45.4, "처리한다", size=SIZE, color=P["orange"], weight="bold")

    def row(name, y, h, items):
        d.box(LEFT, y, CW * 5, h, P["chip"], r=0.01)
        d.text(1.0, y + h / 2, name, size=SIZE, weight="bold", ha="left")
        for score, ids in items.items():
            for i, rid in enumerate(ids):
                col, r = i % 2, i // 2
                n = min(2, len(ids) - r * 2)
                px = cx(score) + (col - (n - 1) / 2) * (PW + 0.7)
                py = y + h - 3.6 - r * (PH + 0.9)
                over = score > 6
                d.box(px - PW / 2, py - PH / 2, PW, PH, P["brown"] if over else P["green"],
                      ec=P["orange"] if over else None, r=0.01)
                d.text(px, py, rid, size=SIZE)

    row("지금", 29.4, 13.2, BEFORE)
    row("대책을\n세운 뒤", 7.6, 17.4, AFTER)
    for s in SCORES:
        d.text(cx(s), 27.2, f"{s}점", size=SIZE, color=P["dim"])
        d.text(cx(s), 5.4, f"{s}점", size=SIZE, color=P["dim"])
    d.ax.plot([line, line], [3.0, 47.0], color=P["accent"], lw=2.0, zorder=6)
    d.text(line, 1.4, "목표 위험 수준(6점까지 받아들인다)", size=SIZE, color=P["accent"])


diagram("86-residual-risk", draw, w=10.4, h=YMAX * 0.104, ymax=YMAX)
