"""CH17 2절 함께 쓰는 계정과 사람마다 준 계정에서 기록이 사람에게 닿는지 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 36.5
W, H = 11.4, 6.0
PANEL_W = 48.0
ROWS = (20.4, 11.8, 3.2)
PANELS = [
    (1.0, "계정 하나를 함께 쓸 때",
     [("직원 네 명", "gray"), ("그만둔 사람", "gray"), ("공격자", "brown")],
     [("admin", 1)], [(0, 0), (1, 0), (2, 0)]),
    (51.0, "사람마다 계정을 줄 때",
     [("준호", "gray"), ("소라", "gray"), ("주문 담당", "gray")],
     [("junho", 0), ("sora", 1), ("order1", 2)], [(0, 0), (1, 1), (2, 2)]),
]


def draw(d):
    P = d.P
    gap = (PANEL_W - 3.0 - 3 * W) / 2
    for x0, title, people, accounts, links in PANELS:
        d.box(x0, 1.0, PANEL_W, YMAX - 2.0, P["chip"])
        d.text(x0 + PANEL_W / 2, YMAX - 3.8, title, size=SIZE + 0.5, weight="bold")
        cols = [x0 + 1.5 + i * (W + gap) for i in range(3)]
        for x, head in zip(cols, ("사람", "계정", "기록")):
            d.text(x + W / 2, 28.6, head, size=SIZE - 0.5, color=P["dim"])
        for (name, color), y in zip(people, ROWS):
            d.box(cols[0], y, W, H, P[color])
            d.text(cols[0] + W / 2, y + H / 2, name, size=SIZE - 0.5)
        for name, row in accounts:
            mid = ROWS[row] + H / 2
            d.box(cols[1], ROWS[row], W, H, P["purple"])
            d.text(cols[1] + W / 2, mid, name, size=SIZE - 0.5)
            d.arrow(cols[1] + W, mid, cols[2], mid)
            d.box(cols[2], ROWS[row], W, H, P["green"])
            d.text(cols[2] + W / 2, mid, f"user={name}", size=SIZE - 1)
        for person, acc in links:
            row = accounts[acc][1]
            color = P["orange"] if people[person][1] == "brown" else None
            d.arrow(cols[0] + W, ROWS[person] + H / 2, cols[1], ROWS[row] + H / 2 + (row - person) * 1.9, color=color)


diagram("17-shared-account", draw, w=10.6, h=YMAX * 0.106, ymax=YMAX)
