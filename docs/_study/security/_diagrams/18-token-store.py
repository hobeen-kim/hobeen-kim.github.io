"""여러 고객사의 토큰이 연동 업체 한 곳에 모이고, 그곳이 뚫리면 모두의 자료가 열린다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    names = ("새싹농장", "다른 고객사", "또 다른 고객사")
    ys = (25.6, 15.4, 5.2)
    d.text(10.5, 37.4, "연결을 누른 회사", size=11.2, weight="bold")
    d.text(50, 37.4, "챗봇 회사", size=11.2, weight="bold")
    d.text(88.6, 37.4, "고객사의 문의 기록", size=11.2, weight="bold")
    d.box(37, 3.2, 26, 31.8, P["gray"], ec=P["orange"], lw=2.2)
    for y, name in zip(ys, names):
        d.box(2, y, 17, 7, P["blue"])
        d.text(10.5, y + 3.5, name, size=10.4)
        d.box(40, y, 20, 7, P["purple"])
        d.text(50, y + 3.5, f"{name}의\n토큰", size=10)
        d.box(80.2, y, 17, 7, P["green"])
        d.text(88.7, y + 3.5, f"{name}의\n문의 기록", size=10)
        d.arrow(19.6, y + 3.5, 39.3, y + 3.5)
        d.arrow(60.6, y + 3.5, 79.6, y + 3.5, color=P["orange"])
    d.text(28, 31.0, "토큰을 맡긴다", size=9.8)
    d.text(71.6, 31.0, "훔친 토큰으로\n들어간다", size=9.8)


diagram("18-token-store", draw, w=10.6, h=4.0, ymax=40)
