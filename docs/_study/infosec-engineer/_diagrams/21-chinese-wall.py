"""CH21 5절 만리장성: 한 회사의 자료를 보면 같은 묶음의 다른 회사가 막힌다 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 44
COL_W, COL_GAP = 28.0, 7.0
STAGES = [("아직 아무것도 안 봤다", {}),
          ("A를 본 뒤", {"A": "본 것", "B": "막힘"}),
          ("C까지 본 뒤", {"A": "본 것", "B": "막힘", "C": "본 것", "D": "막힘"})]
CLASSES = [("비료 회사", "AB"), ("종묘 회사", "CD")]


def draw(d):
    P = d.P
    for i, (title, seen) in enumerate(STAGES):
        x = 1.0 + i * (COL_W + COL_GAP)
        d.text(x + COL_W / 2, 41.4, title, size=SIZE + 0.5, weight="bold")
        for r, (name, firms) in enumerate(CLASSES):
            y = 20.8 - r * 19.6
            d.box(x, y, COL_W, 17.6, P["chip"])
            d.text(x + COL_W / 2, y + 14.6, name, size=SIZE - 0.5, color=P["dim"])
            for n, firm in enumerate(firms):
                bx, state = x + 1.6 + n * 12.8, seen.get(firm, "열림")
                blocked, read = state == "막힘", state == "본 것"
                d.box(bx, y + 1.6, 12.0, 10.4, P["bg" if blocked else "green"],
                      ec=P["orange"] if blocked else P["accent"] if read else None, lw=2.4 if blocked or read else 1.4)
                d.text(bx + 6.0, y + 8.6, firm, size=SIZE + 1, weight="bold")
                d.text(bx + 6.0, y + 4.2, state, size=SIZE - 1, color=P["orange"] if blocked else None)
        if i < len(STAGES) - 1:
            d.arrow(x + COL_W + 1.0, 21.0, x + COL_W + COL_GAP - 1.0, 21.0, lw=2.2)


diagram("21-chinese-wall", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
