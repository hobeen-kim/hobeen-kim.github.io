"""38장 4절: 한 칸에 적을 때와 두 칸으로 나눌 때 들어오는 파드 (light/dark PNG)."""
from _common import diagram

PODS = [("farm-dev", "field-stats"), ("farm-dev", "farm-api"), ("farm", "field-stats")]


def panel(d, x, title, rows, passed):
    P = d.P
    d.text(x + 23, 47, title, size=11.5)
    for y, h, lines in rows:
        d.box(x, y, 46, h, P["green"], ec=P["accent"], lw=1.8)
        d.text(x + 2, y + h / 2, lines, size=10, ha="left")
    for i, ((ns, app), ok) in enumerate(zip(PODS, passed)):
        px = x + i * 16
        d.box(px, 6, 14, 9, P["blue" if ok else "chip"])
        d.text(px + 7, 10.5, f"{ns}의\n{app}", size=9.6, color=P["text"] if ok else P["dim"])
        d.text(px + 7, 2.8, "O" if ok else "X", size=13, weight="bold",
               color=P["accent"] if ok else P["orange"])


def draw(d):
    P = d.P
    panel(d, 1, "한 칸", [(25, 14, "- 네임스페이스가 farm-dev\n   그리고\n   라벨이 app: field-stats")], (True, False, False))
    panel(d, 53, "두 칸", [(34, 7, "- 네임스페이스가 farm-dev"), (23, 7, "- farm에 있고 라벨이 app: field-stats")], (True, True, True))
    d.text(76, 32, "또는", size=10.5, color=P["dim"])
    for x in (24, 76):
        d.arrow(x, 22, x, 16)
    d.ax.plot([50, 50], [2, 48], color=P["edge"], lw=1, ls=":")


diagram("38-one-or-two", draw, w=10.5, h=5, ymax=50)
