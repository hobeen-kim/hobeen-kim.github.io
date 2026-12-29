"""27장 4절: 못 가는 컨트롤 플레인까지 0개로 세면 셋째 파드가 갈 곳이 없고, 빼고 세면 놓인다 (light/dark PNG)."""
from _common import diagram


def panel(d, x, title, honor):
    P = d.P
    d.text(x + 23, 39, title, size=11.5)
    for i, (name, n) in enumerate((("control-\nplane", 0), ("worker", 1), ("worker2", 1))):
        nx = x + i * 15.6
        skip = honor and i == 0
        d.box(nx, 11, 14.6, 25, P["bg"] if skip else P["chip"], ec=None)
        d.text(nx + 7.3, 32, name, size=10, color=P["dim"] if skip else None)
        for k in range(n):
            d.box(nx + 1.6, 12.6, 11.4, 5.6, P["blue"])
            d.text(nx + 7.3, 15.4, "farm-api", size=9.5)
        if i == 1:
            d.box(nx + 1.6, 20.2, 11.4, 5.6, P["bg"], ec=P["accent"] if honor else P["orange"], lw=2.4)
            d.text(nx + 7.3, 23, "셋째", size=9.5, color=P["accent"] if honor else P["orange"])
        count = "세지 않는다" if skip else ("0" if i == 0 else ("1 → 2" if i == 1 else "1"))
        d.text(nx + 7.3, 8, count, size=10.5, color=P["dim"] if skip else None)
    d.text(x + 23, 3, "차이 2 - 1 = 1, 놓는다" if honor else "차이 2 - 0 = 2, 못 놓는다", size=10.5,
           color=P["accent"] if honor else P["orange"])


def draw(d):
    panel(d, 1, "적지 않으면 (Ignore)", False)
    panel(d, 53, "nodeTaintsPolicy: Honor", True)


diagram("27-spread-count", draw, w=11, h=4.6, ymax=42)
