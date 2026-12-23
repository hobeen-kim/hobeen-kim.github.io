"""CH50 1절 공유기를 거치는 방식과 단말끼리 바로 잇는 방식 (light/dark PNG)."""
from _common import diagram

SIZE = 11


def draw(d):
    P = d.P

    def node(x, y, w, label, color):
        d.box(x, y, w, 5.4, P[color])
        d.text(x + w / 2, y + 2.7, label, size=SIZE)

    def link(points, **kw):
        d.ax.plot(*zip(*points), color=kw.get("color", P["dim"]), lw=1.6, ls=kw.get("ls", "-"), zorder=1)

    # 인프라스트럭처
    d.text(33, 48.6, "인프라스트럭처 모드", size=SIZE + 1.5, weight="bold")
    d.box(24, 39.6, 18, 5.4, P["bg"], ec=P["accent"], lw=2.2)
    d.text(33, 42.3, "방화벽", size=SIZE)
    d.box(1, 1, 64, 35.4, P["chip"])
    d.text(4, 33.8, "확장 서비스 세트(ESS)", size=SIZE, color=P["dim"], ha="left")
    d.text(62, 33.8, "이름은 모두 saessak-field", size=SIZE, color=P["dim"], ha="right")
    link([(16.5, 25.2), (16.5, 29.2), (49.5, 29.2), (49.5, 25.2)])
    link([(33, 29.2), (33, 39.4)])
    for x, ap, bssid, devices in (
            (3, "공유기 1", "BSSID 끝이 40", ["온습도 센서", "카메라"]),
            (36, "공유기 2", "BSSID 끝이 41", ["준호의 휴대폰", "태블릿"])):
        d.box(x, 2.4, 27, 23, P["bg"])
        d.text(x + 13.5, 4.4, "기본 서비스 세트(BSS)", size=SIZE - 1, color=P["dim"])
        d.box(x + 5, 17.6, 17, 6.6, P["blue"])
        d.text(x + 13.5, 22.1, ap, size=SIZE)
        d.text(x + 13.5, 19.4, bssid, size=SIZE - 1.5)
        for i, name in enumerate(devices):
            nx = x + 1 + i * 12.8
            node(nx, 7.2, 12.2, name, "gray")
            d.arrow(nx + 6.1, 12.8, x + 10 + i * 7, 17.4, style="<|-|>", lw=1.5)

    # 애드혹
    d.text(84, 48.6, "애드혹 모드", size=SIZE + 1.5, weight="bold")
    d.box(69, 1, 30, 35.4, P["chip"])
    d.text(84, 33.8, "공유기도 방화벽도 없다", size=SIZE, color=P["dim"])
    node(78, 23, 12, "노트북", "gray")
    node(70.4, 7.2, 10, "휴대폰", "gray")
    node(87.6, 7.2, 10, "태블릿", "gray")
    d.arrow(81.6, 22.8, 76.4, 13, style="<|-|>", lw=1.5)
    d.arrow(86.4, 22.8, 91.6, 13, style="<|-|>", lw=1.5)
    d.arrow(80.8, 9.9, 87.2, 9.9, style="<|-|>", lw=1.5)


diagram("50-wlan-modes", draw, w=11.5, h=5.8, ymax=51)
