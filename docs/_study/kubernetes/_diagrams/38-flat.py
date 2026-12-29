"""38장 1절: 폴리시가 없을 때 필요한 길과 필요 없는데 열린 길 (light/dark PNG)."""
from _common import diagram


def scene(d, after):
    P = d.P
    d.box(20, 3, 78, 25, P["chip"])
    d.text(22, 25.4, "네임스페이스 farm", size=9.5, color=P["dim"], ha="left")
    d.box(50, 33, 48, 12, P["chip"])
    d.text(52, 42.4, "네임스페이스 farm-dev", size=9.5, color=P["dim"], ha="left")
    d.box(1, 8, 12, 9, P["gray"])
    d.text(7, 12.5, "손님", size=11)
    for x, name in ((25, "farm-web"), (52, "farm-api"), (79, "farm-db")):
        d.box(x, 8, 15, 9, P["blue"])
        d.text(x + 7.5, 12.5, name, size=11)
    d.box(66, 34.5, 16, 6, P["blue"])
    d.text(74, 37.5, "시험용 farm-api", size=10.2)
    d.arrow(13.4, 12.5, 24.6, 12.5)
    d.arrow(40.4, 12.5, 51.6, 12.5)
    d.arrow(67.4, 12.5, 78.6, 12.5)
    bad = P["edge"] if after else P["orange"]
    style = dict(color=bad, ls=":" if after else "-", lw=1.4 if after else 1.8)
    d.path([(32.5, 17.4), (32.5, 21.6), (83, 21.6), (83, 17.4)], **style)
    d.path([(69, 34.2), (69, 25), (61, 25), (61, 17.4)], **style)
    d.path([(79, 34.2), (79, 28.5), (89, 28.5), (89, 17.4)], **style)
    if after:
        for x, y in ((57.8, 21.6), (69, 30.6), (79, 31)):
            d.text(x, y, "x", size=15, color=P["orange"], weight="bold")


if __name__ == "__main__":
    diagram("38-flat", lambda d: scene(d, False), w=10, h=4.6, ymax=46)
