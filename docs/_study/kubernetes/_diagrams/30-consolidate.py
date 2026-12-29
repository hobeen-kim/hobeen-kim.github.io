"""30장 3절: 요청의 합이 절반에 못 미치는 노드 셋을 둘로 합친다 (light/dark PNG)."""
from _common import diagram

W, H, UNIT = 13.4, 24, 24 / 2000      # 노드 하나의 폭과 높이, 1m의 높이
BEFORE = [("노드 1", [("farm-api", 500), ("farm-web", 300)]),
          ("노드 2", [("farm-api", 500), ("farm-web", 300)]),
          ("노드 3", [("farm-api", 500), ("field-stats", 200)])]
AFTER = [("노드 1", [("farm-api", 500), ("farm-web", 300), ("farm-api", 500, True)]),
         ("노드 2", [("farm-api", 500), ("farm-web", 300), ("field-stats", 200, True)]),
         ("노드 3", None)]


def node(d, x, name, pods):
    P = d.P
    d.text(x + W / 2, 34.4, name, size=10.5, color=P["dim"] if pods is None else P["text"])
    if pods is None:
        d.ax.plot([x, x + W, x + W, x, x], [7, 7, 7 + H, 7 + H, 7], color=P["dim"], lw=1.3, ls=(0, (4, 3)))
        d.text(x + W / 2, 7 + H / 2, "지웠다", size=10.5, color=P["dim"])
        return
    d.box(x, 7, W, H, P["chip"])
    y = 7.35
    for label, m, *moved in pods:
        h = m * UNIT
        d.box(x + 0.7, y, W - 1.4, h - 0.35, P["blue"], ec=P["orange"] if moved else None, lw=1.8 if moved else 1.2)
        d.text(x + W / 2, y + (h - 0.35) / 2, f"{label} {m}m" if m < 400 else f"{label}\n{m}m", size=9.2 if m < 250 else 9.6)
        y += h
    total = sum(p[1] for p in pods)
    d.text(x + W / 2, 4.2, f"{total}m\n({total // 20}%)", size=10, color=P["accent"])


def draw(d):
    P = d.P
    for i, (name, pods) in enumerate(BEFORE):
        node(d, 1.5 + i * 15, name, pods)
    for i, (name, pods) in enumerate(AFTER):
        node(d, 55 + i * 15, name, pods)
    d.arrow(46.8, 19, 53.4, 19)
    d.text(23.2, 38.2, "합치기 전", size=11)
    d.text(76.7, 38.2, "합친 뒤", size=11)


diagram("30-consolidate", draw, w=12, h=4.9, ymax=40.5)
