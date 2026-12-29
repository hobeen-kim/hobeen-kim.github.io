"""21장 3절: 컨피그맵을 고친 뒤 새 값이 환경 변수, 파일, nginx에 닿는 때 (light/dark PNG)."""
from _common import diagram

X0, X1 = 27, 97
T = {"apply": 0, "file": 58, "reload": 74, "end": 100}
# 이름, 새 값이 되는 때(없으면 끝까지 옛 값)
ROWS = [("컨피그맵", 0, 31.5), ("환경 변수\n(farm-api)", None, 23), ("붙인 파일\n(default.conf)", 58, 14.5),
        ("nginx가 쓰는 설정", 74, 6)]
H = 5.6


def draw(d):
    P = d.P
    at = lambda t: X0 + 6 + (X1 - X0 - 6) * t / 100
    for name, new, y in ROWS:
        d.text(13, y + H / 2, name, size=10)
        edge = at(new) if new is not None else X1
        d.box(X0, y, edge - X0, H, P["gray"])
        d.text((X0 + edge) / 2 if edge - X0 > 12 else X0 + (edge - X0) / 2, y + H / 2, "옛 값", size=9.5, color=P["dim"])
        if new is not None:
            d.box(edge, y, X1 - edge, H, P["green"])
            d.text((edge + X1) / 2, y + H / 2, "새 값", size=9.5)
    for t, label in ((0, "고쳐 넣음"), (58, "58초 뒤"), (74, "다시 읽힘")):
        d.ax.plot([at(t)] * 2, [4.3, 39.4], color=P["accent"], lw=1.3, ls=":", zorder=6)
        d.text(at(t), 41.3, label, size=9.5, color=P["dim"])


diagram("21-when-applied", draw, w=10.5, h=4.5, ymax=43.5)
