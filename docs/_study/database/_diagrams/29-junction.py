"""29장 1절: 회원과 작물이 만나는 칸마다 상담사 한 명을 적은 격자와, 칸 하나가 행 하나가 된 assignment (light/dark PNG)."""
from _common import ROW_H, badge, cell, diagram, table

CROPS = ["토마토", "고추", "상추", "딸기"]
GRID = [("민지네 농장", {0: "준호", 3: "민서"}), ("초록영농조합", {0: "준호"}), ("햇살농협", {3: "민서"}),
        ("들꽃마을", {}), ("바람골농장", {1: "도윤"})]
MEMBER = {"민지네 농장": "1042", "초록영농조합": "1043", "햇살농협": "1044", "들꽃마을": "1045", "바람골농장": "1046"}
STAFF = {"준호": "3", "도윤": "5", "민서": "8"}


def draw(d):
    P = d.P
    top, x0, w0, w = 25.2, 1, 15, 9
    d.text(x0, top + 1.4, "회원과 작물이 만나는 자리", size=10.5, ha="left")
    for i, s in enumerate(CROPS):
        cell(d, x0 + w0 + i * w, top - ROW_H, w, s, P["gray"], size=9.5)
    rows, n = [], 0
    for r, (name, picks) in enumerate(GRID):
        y = top - ROW_H * (r + 2)
        cell(d, x0, y, w0, name, P["gray"], size=9.5)
        for i in range(4):
            s = picks.get(i, "")
            cell(d, x0 + w0 + i * w, y, w, s, P["blue" if s else "bg"])
            if s:
                n += 1
                badge(d, x0 + w0 + i * w + 0.2, y + ROW_H - 0.2, n)
                rows.append((MEMBER[name], str(i + 1), STAFF[s]))
    d.arrow(54, 12.8, 61.5, 12.8, lw=2.0)
    ys = table(d, 66, top, "assignment", ("member_id", "crop_id", "staff_id"), rows, (12, 10, 10.5))
    for i, y in enumerate(ys):
        badge(d, 66.2, y + ROW_H / 2 - 0.2, i + 1)
    # 기본 키가 되는 두 컬럼
    d.ax.plot([66, 66, 88, 88], [3.4, 2.6, 2.6, 3.4], color=P["accent"], lw=1.6, zorder=5)
    d.text(77, 1.2, "묶어서 기본 키", size=9.5, color=P["accent"])


diagram("29-junction", draw, w=10, h=2.9, xmax=100, ymax=29)
