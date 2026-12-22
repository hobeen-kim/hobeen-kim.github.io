"""CH06 4~5절 클라이언트가 자기를 증명하는 세 방법에서 저마다 갖는 것과 오가는 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.text(33, 44, "배치가 갖는 것", size=10, color=P["dim"])
    d.text(59, 44, "오가는 것", size=10, color=P["dim"])
    d.text(85, 44, "Keycloak이 갖는 것", size=10, color=P["dim"])
    rows = [
        ("시크릿", "시크릿", "시크릿 그대로", "같은 시크릿", "orange"),
        ("서명한 JWT", "개인 키", "60초 동안 쓰는\n서명한 글", "공개 키", None),
        ("연합 신원", "쿠버네티스가\n넣어 준 토큰", "그 토큰", "쿠버네티스의\n공개 키", None),
    ]
    for i, (name, mine, sent, theirs, color) in enumerate(rows):
        y = 30 - i * 14
        d.text(1.5, y + 5, name, size=11.4, ha="left")
        d.box(23, y, 20, 10, P["blue"])
        d.text(33, y + 5, mine, size=10.4)
        d.box(75, y, 20, 10, P["purple"])
        d.text(85, y + 5, theirs, size=10.4)
        d.arrow(43.6, y + 3.4, 74.4, y + 3.4, color=P[color] if color else None)
        d.text(59, y + (6.2 if "\n" not in sent else 7.6), sent, size=10)


diagram("06-client-proof", draw, w=10.5, h=4.6, ymax=46)
