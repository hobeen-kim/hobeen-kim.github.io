"""31장 2절: 한 노드 안에서 파드마다 가상 랜선 한 가닥과 길 한 줄이 있다 (light/dark PNG)."""
from _common import diagram

# 파드 이름, 주소, 노드 쪽 랜선의 이름, 상자의 왼쪽
PODS = [("box", "10.244.1.247", "veth5620a5f8", 11),
        ("farm-web", "10.244.1.248", "veth4fb0e5e0", 38.5),
        ("farm-api", "10.244.1.249", "veth5929f59d", 66)]


def draw(d):
    P = d.P
    d.box(5, 8, 90, 49.5, P["chip"])
    d.text(7, 55, "노드 saessak-worker2", size=10.5, ha="left")

    d.box(9, 13.5, 82, 15.5, P["green"])
    d.text(50, 16, "노드의 라우팅 표", size=10.5)

    for name, ip, veth, x in PODS:
        cx = x + 11.5
        d.box(x, 40.5, 23, 11.5, P["blue"])
        d.text(cx, 49.2, name, size=11)
        d.box(x + 3, 41.7, 17, 5, P["bg"])
        d.text(cx, 44.2, f"eth0  {ip}", size=8.5)
        d.arrow(cx, 40.1, cx, 27.8, style="<|-|>")
        d.text(cx + 1.2, 34.4, veth, size=9, color=P["dim"], ha="left")
        d.box(x - 0.6, 18.6, 24.2, 8.6, P["bg"])
        d.text(cx, 22.9, f"{ip}은\n{veth}로", size=9)

    d.arrow(50, 13.1, 50, 8.6)
    d.box(37, 3.4, 26, 5, P["gray"], ec=P["accent"])
    d.text(50, 5.9, "노드의 eth0  172.18.0.5", size=9.5)


diagram("31-one-node", draw, w=10, h=5.7, ymax=59)
