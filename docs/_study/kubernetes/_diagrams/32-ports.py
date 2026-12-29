"""32장 4절: 서비스는 80번으로 받아 http라는 이름의 포트로 넘기고, 그 이름이 몇 번인지는 파드마다 정한다 (light/dark PNG)."""
from _common import diagram

PODS = [("옛 파드", "8080", 26), ("새 파드", "9090", 9)]


def draw(d):
    P = d.P
    d.box(2, 14, 19, 8, P["blue"])
    d.text(11.5, 18, "farm-web\nhttp://farm-api", size=10)
    d.box(36, 9, 24, 18, P["green"])
    d.text(48, 24, "서비스 farm-api", size=10.5)
    d.text(48, 18.4, "port: 80", size=10.5)
    d.text(48, 13.2, "targetPort: http", size=10.5)
    d.arrow(21.4, 18, 35.6, 18)
    d.text(28.5, 19.8, "80번으로", size=9.5, color=P["dim"])
    for name, port, y in PODS:
        d.box(74, y - 6, 24, 12, P["blue"])
        d.text(86, y + 2.4, name, size=10.5)
        d.text(86, y - 2.4, f"http = {port}", size=10.5)
        d.arrow(60.4, 18 + (y - 17.5) * 0.35, 73.6, y)
    d.text(65, 27.8, "8080번으로", size=9.5, color=P["dim"])
    d.text(65, 7.2, "9090번으로", size=9.5, color=P["dim"])


diagram("32-ports", draw, w=9.5, h=3.4, ymax=34)
