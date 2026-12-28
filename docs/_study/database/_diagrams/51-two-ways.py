"""51장 3절: SERIALIZABLE에서 MySQL은 잠가서 기다리게 하고, PostgreSQL은 지켜보다가 커밋할 때 되돌리는 모습 (light/dark PNG)."""
from _common import diagram

W, GAP, LANE = 46.0, 6.0, 21.5   # 묶음의 폭, 사이, 칸의 폭. 축 한 단위는 0.1인치다
TOP = 35.0


def panel(d, x0, title, steps):
    """steps: (누구, 위쪽 끝, 높이, 글, 색, 테두리)."""
    P = d.P
    d.text(x0 + W / 2, 41.6, title, size=11.5)
    d.text(x0 + LANE / 2, 37.6, "A (준호)", size=9.5, color=P["dim"])
    d.text(x0 + W - LANE / 2, 37.6, "B (도윤)", size=9.5, color=P["dim"])
    for who, top, h, label, fc, ec in steps:
        x = x0 if who == "a" else x0 + W - LANE
        d.box(x, TOP - top - h, LANE, h, P[fc], ec=P[ec] if ec else None, lw=2.4 if ec else 1.4)
        d.text(x + LANE / 2, TOP - top - h / 2, label, size=10)


def draw(d):
    x = 1 + W + GAP / 2
    d.ax.plot([x, x], [1.0, 42.6], color=d.P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)
    panel(d, 1, "MySQL: 읽은 행을 잠근다", [
        ("a", 0.0, 5.0, "2명을 본다\n(두 행에 공유 락)", "blue", None),
        ("b", 5.8, 5.0, "2명을 본다\n(두 행에 공유 락)", "blue", None),
        ("a", 11.6, 10.8, "준호를 빼려 한다\n\nB의 공유 락을\n기다린다", "brown", None),
        ("b", 17.4, 5.0, "도윤을 빼려 한다\n1213으로 되돌아간다", "brown", "orange"),
        ("a", 23.2, 3.4, "준호를 뺐다", "brown", None),
        ("a", 27.4, 3.4, "커밋", "gray", None),
    ])
    panel(d, 1 + W + GAP, "PostgreSQL: 읽었다고 적어 둔다", [
        ("a", 0.0, 5.0, "2명을 본다\n(적어 둔다)", "blue", None),
        ("b", 5.8, 5.0, "2명을 본다\n(적어 둔다)", "blue", None),
        ("a", 11.6, 3.4, "준호를 뺀다", "brown", None),
        ("b", 15.8, 3.4, "도윤을 뺀다", "brown", None),
        ("a", 20.0, 3.4, "커밋", "gray", None),
        ("b", 24.2, 5.0, "커밋하려 한다\n40001로 되돌아간다", "gray", "orange"),
    ])


diagram("51-two-ways", draw, w=10, h=4.35, xmax=100, ymax=43.5)
