"""07장 1절: 컨테이너마다 주소가 있고, 가상 랜선으로 브리지에 꽂혀 바깥으로 나간다 (light/dark PNG)."""
from _common import diagram

# 이름, 주소, 컨테이너 상자의 왼쪽
BOXES = [("farm-api", "172.17.0.3", 13), ("다른 컨테이너", "172.17.0.4", 54)]


def draw(d):
    P = d.P
    d.box(8, 11, 84, 46.5, P["chip"])
    d.text(10, 55, "도커가 도는 리눅스", size=10.5, ha="left")

    for name, ip, x in BOXES:
        cx = x + 16.5
        d.box(x, 35.5, 33, 17, P["blue"])
        d.text(cx, 49.7, name, size=11)
        d.box(x + 1.5, 41.2, 12.5, 6, P["bg"])
        d.text(x + 7.75, 44.2, "lo\n127.0.0.1", size=8.5)
        d.box(cx - 0.3, 37, 15.2, 6, P["bg"])
        d.text(cx + 7.3, 40, f"eth0\n{ip}", size=8.5)
        d.arrow(cx + 7.3, 36.6, cx + 7.3, 27.4, style="<|-|>")

    d.text(35.6, 31.6, "가상 랜선(veth)", size=9.5, color=P["dim"], ha="right")

    d.box(13, 20.5, 74, 6.5, P["green"])
    d.text(50, 23.8, "브리지 docker0   172.17.0.1", size=11)

    d.arrow(50, 20.1, 50, 15.2)
    d.text(51.5, 17.8, "출발지 주소를 서버의 것으로 바꿔서", size=9.5, color=P["dim"], ha="left")
    d.box(36, 8, 28, 6.8, P["gray"], ec=P["accent"])
    d.text(50, 11.4, "서버의 랜카드 eth0", size=10)
    d.arrow(50, 7.6, 50, 4.6)
    d.text(50, 2.6, "바깥 네트워크", size=10.5)


diagram("07-bridge", draw, w=9.5, h=5.6, ymax=59)
