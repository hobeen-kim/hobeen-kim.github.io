"""CH69 2절 HTTP와 TCP 사이에 놓인 TLS와 그 안의 하위 프로토콜 (light/dark PNG)."""
from _common import diagram

SIZE = 11


def draw(d):
    P = d.P
    d.box(12, 41.2, 86, 6.4, P["gray"])
    d.text(55, 44.4, "HTTP", size=SIZE)

    d.box(12, 14.6, 86, 24.4, P["chip"], ec=P["accent"], lw=2.2)
    parts = [("핸드셰이크", "Handshake, 22"), ("암호 명세 변경", "Change Cipher Spec, 20"),
             ("경고", "Alert, 21"), ("응용 데이터", "Application Data, 23")]
    w = 19.6
    for i, (name, en) in enumerate(parts):
        x = 14 + i * (w + 1.2)
        d.box(x, 26.6, w, 10.4, P["purple"])
        d.text(x + w / 2, 33.4, name, size=SIZE)
        d.text(x + w / 2, 29.6, en, size=SIZE - 1.5)
    d.box(14, 16.4, 82, 7.6, P["purple"], ec=P["accent"], lw=1.8)
    d.text(55, 20.2, "레코드(Record): 나누고, 무결성을 붙이고, 암호화한다", size=SIZE)

    d.box(12, 7.6, 86, 5.2, P["blue"])
    d.text(55, 10.2, "TCP", size=SIZE)
    d.box(12, 1, 86, 5.2, P["blue"])
    d.text(55, 3.6, "IP", size=SIZE)
    d.text(6, 26.8, "TLS", size=SIZE + 2, color=P["accent"], weight="bold")


diagram("69-tls-stack", draw, w=10.4, h=5.1, ymax=49)
