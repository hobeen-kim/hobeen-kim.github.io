"""33장 3절: Cluster는 다른 노드로 넘기며 출발지를 바꾸고, Local은 자기 노드의 파드에게만 보낸다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    for title, x0 in (("externalTrafficPolicy: Cluster", 1), ("externalTrafficPolicy: Local", 51.5)):
        d.box(x0, 1, 47.5, 45, P["bg"])
        d.text(x0 + 2, 43, title, size=10.5, ha="left")
        local = x0 > 50
        d.box(x0 + 16.7, 33, 14, 7, P["gray"])
        d.text(x0 + 23.7, 36.5, "손님\n172.18.0.6", size=9.5)
        for name, ip, dx in (("컨트롤 플레인", "172.18.0.4", 2), ("saessak-worker2", "172.18.0.5", 25.5)):
            d.box(x0 + dx, 3, 20, 20, P["chip"])
            d.text(x0 + dx + 10, 6.4, f"{name}\n{ip}", size=9.5)
        d.box(x0 + 27.5, 11.5, 16, 8.5, P["blue"])
        if local:
            d.arrow(x0 + 19, 32.6, x0 + 13, 23.5, color=P["orange"], ls="--")
            d.text(x0 + 12, 15.8, "파드가 없다\n버린다", size=9.5, color=P["orange"])
            d.arrow(x0 + 28.5, 32.6, x0 + 35.5, 20.4)
            d.text(x0 + 35.5, 15.8, "farm-web의 로그\n172.18.0.6", size=9.5)
        else:
            d.arrow(x0 + 19, 32.6, x0 + 13, 20.4)
            d.box(x0 + 5.5, 11.5, 13, 8.5, P["green"])
            d.text(x0 + 12, 15.8, "출발지를\n172.18.0.4로", size=9.5)
            d.arrow(x0 + 18.9, 15.8, x0 + 27.2, 15.8)
            d.text(x0 + 35.5, 15.8, "farm-web의 로그\n172.18.0.4", size=9.5)


diagram("33-client-address", draw, w=11, h=5.1, ymax=47)
