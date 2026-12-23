"""CH72 3절 바깥에서 닿지 못하는 곳을 web을 시켜 여는 SSRF (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 14, 17, 11, P["brown"])
    d.text(9.5, 19.5, "공격자\n198.51.100.23", size=12)
    d.box(27, 2, 5, 34, P["bg"], ec=P["accent"], lw=2.2)
    d.text(29.5, 10.5, "방\n화\n벽", size=12, color=P["accent"])
    d.box(41, 14, 18, 11, P["blue"])
    d.text(50, 19.5, "web\n사진을 받아 온다", size=12)

    targets = [("web 안의 통계 화면\n127.0.0.1", "green"), ("안쪽 서버\n192.168.20.0/24", "green"),
               ("클라우드의 메타데이터\n169.254.169.254", "green")]
    for i, (label, color) in enumerate(targets):
        y = 27 - i * 12.5
        d.box(77, y, 22, 9, P[color])
        d.text(88, y + 4.5, label, size=11.5)
        d.arrow(59.4, 19.5, 76.6, y + 4.5, color=P["orange"])

    d.arrow(18.4, 21.6, 40.6, 21.6, color=P["orange"])
    d.text(22.6, 24.4, "사진 주소", size=11)
    d.path([(9.5, 25.6), (9.5, 33), (26.6, 33)], color=P["dim"], ls="--")
    d.text(17.4, 35, "직접 열면 막힌다", size=11, color=P["dim"])
    d.text(67, 34.4, "대신 연다", size=11)


diagram("72-ssrf", draw, w=11, h=4.4, ymax=38)
