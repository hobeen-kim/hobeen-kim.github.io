"""CH60 2절 방화벽의 방식마다 패킷의 어디까지 보나 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 47
X0, X1, X2, X3 = 25.0, 41.0, 57.0, 77.0      # IP 헤더, TCP 헤더, 내용의 경계
PACKET = [(X0, X1, "IP 헤더", "주소"), (X1, X2, "TCP 헤더", "포트, 플래그"), (X2, X3, "내용", "요청, 파일")]
ROWS = [
    ("패킷 필터링", X2, "없음"),
    ("상태 기반 검사", X2, "연결 표"),
    ("서킷 게이트웨이", X2, "연결을 대신 맺음"),
    ("응용 게이트웨이", X3, "연결을 대신 맺음"),
    ("차세대 방화벽", X3, "연결 표, 사용자"),
]


def draw(d):
    P = d.P
    for a, b, name, what in PACKET:
        d.box(a + 0.3, 37.4, b - a - 0.6, 8.4, P["blue"])
        d.text((a + b) / 2, 43.4, name, size=SIZE)
        d.text((a + b) / 2, 39.9, what, size=SIZE - 1)
    d.text(12.5, 41.6, "패킷 하나", size=SIZE, color=P["dim"])
    d.text(89, 41.6, "그 밖에 쓰는 것", size=SIZE, color=P["dim"])
    for i, (name, end, more) in enumerate(ROWS):
        y = 29.6 - i * 7.2
        d.text(23, y + 2.4, name, size=SIZE, ha="right")
        d.box(X0 + 0.3, y, end - X0 - 0.6, 4.8, P["bg"], ec=P["accent"], lw=2.2)
        d.text((X0 + end) / 2, y + 2.4, "본다", size=SIZE - 0.5, color=P["accent"])
        if end < X3:
            d.box(X2 + 0.3, y, X3 - X2 - 0.6, 4.8, P["chip"], lw=1.0)
            d.text((X2 + X3) / 2, y + 2.4, "못 본다", size=SIZE - 0.5, color=P["dim"])
        d.text(89, y + 2.4, more, size=SIZE)


diagram("60-filter-depth", draw, w=10.6, h=YMAX * 0.106, ymax=YMAX)
