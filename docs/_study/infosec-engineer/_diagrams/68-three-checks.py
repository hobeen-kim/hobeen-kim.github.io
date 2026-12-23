"""CH68 2절 메일 한 통에서 SPF, DKIM, DMARC가 보는 자리 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("접속한 주소", "203.0.113.20", "gray"),
    ("봉투의 MAIL FROM", "sora@saessak.example", "gray"),
    ("DKIM 서명의 d=", "saessak.example", "blue"),
    ("편지지의 From", "sora@saessak.example", "green"),
]


def draw(d):
    P = d.P
    h, step, top = 7.0, 9.2, 31.6
    mid = []
    for i, (name, value, color) in enumerate(ROWS):
        y = top - i * step
        d.box(1, y, 39, h, P[color])
        d.text(3, y + h / 2, name, size=11, ha="left")
        d.text(38.4, y + h / 2, value, size=11, ha="right")
        mid.append(y + h / 2)

    def check(x, y, w, name, sub, ec=None):
        d.box(x, y - 4.4, w, 8.8, P["purple"], ec=ec, lw=2.6 if ec else 1.4)
        d.text(x + w / 2, y + 1.7, name, size=12, weight="bold")
        d.text(x + w / 2, y - 1.9, sub, size=10)

    y_spf, y_dkim = (mid[0] + mid[1]) / 2, mid[2]
    check(52, y_spf, 20, "SPF", "허락한 주소인가")
    check(52, y_dkim, 20, "DKIM", "서명이 맞나")
    y_dmarc = (mid[2] + mid[3]) / 2
    check(80, y_dmarc, 19, "DMARC", "From과 맞나", ec=P["accent"])
    d.arrow(40.4, mid[0], 51.7, y_spf + 1.4)
    d.arrow(40.4, mid[1], 51.7, y_spf - 1.4)
    d.arrow(40.4, mid[2], 51.7, y_dkim)
    d.path([(72.4, y_spf), (89.5, y_spf), (89.5, y_dmarc + 4.8)])
    d.arrow(72.4, y_dkim, 79.6, y_dmarc + 1.6)
    d.arrow(40.4, mid[3], 79.6, y_dmarc - 2.4)


diagram("68-three-checks", draw, w=11, h=4.4, ymax=40)
