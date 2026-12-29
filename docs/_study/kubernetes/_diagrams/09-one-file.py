"""09장 2절: compose.yaml 하나가 네트워크, 볼륨, 컨테이너 셋을 만들고 요청이 안에서 이어진다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(24, 4, 74, 43, P["chip"])
    d.text(26, 44.3, "서버", size=11, ha="left")

    d.box(37, 38, 22, 6.5, P["bg"], ec=P["accent"], lw=2)
    d.text(48, 41.3, "compose.yaml", size=11)
    d.arrow(48, 37.7, 48, 33.4, ls="--", color=P["dim"])
    d.text(49.5, 35.6, "docker compose up -d", size=9.5, color=P["dim"], ha="left")

    d.box(27, 17, 68, 16, P["bg"])
    d.text(29, 30.7, "네트워크 saessak_default", size=9.5, color=P["dim"], ha="left")
    for x, name, port in ((29.5, "farm-web", "80"), (52, "farm-api", "8080"), (74.5, "farm-db", "5432")):
        d.box(x, 19, 18, 9.3, P["blue"])
        d.text(x + 9, 25.3, name, size=11)
        d.text(x + 9, 21.6, port, size=9.5, color=P["dim"])
    d.arrow(47.9, 23.6, 51.6, 23.6)
    d.arrow(70.4, 23.6, 74.1, 23.6)

    d.box(71, 6.5, 25, 6, P["green"])
    d.text(83.5, 9.6, "볼륨 saessak_farm-db", size=9.5)
    d.arrow(83.5, 18.6, 83.5, 13.0)

    d.box(2, 19, 13, 9.3, P["gray"])
    d.text(8.5, 23.6, "브라우저", size=10.5)
    d.arrow(15.4, 23.6, 29.1, 23.6, color=P["orange"])
    d.text(19.4, 25.7, "8080", size=9.5)


diagram("09-one-file", draw, w=10, h=4.9, ymax=49)
