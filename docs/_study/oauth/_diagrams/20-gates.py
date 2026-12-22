"""CH20 1절 요청 하나가 컨트롤러에 닿기까지 지나는 문 셋 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 17.6, 12.5, 9.6, P["gray"])
    d.text(7.2, 22.4, "토큰을 붙인\n요청", size=10.3)
    gates = (
        (19.5, "토큰 확인", "서명, iss, aud, exp", "설정", "401"),
        (42.5, "주소마다의 규칙", "스코프", "보안 설정", "403"),
        (65.5, "메서드의 규칙", "역할, 밭의 주인", "컨트롤러", "403"),
    )
    d.arrow(14.2, 22.4, 18.8, 22.4)
    for i, (x, name, what, where, code) in enumerate(gates):
        d.box(x, 15.6, 17, 13.6, P["green"])
        d.text(x + 8.5, 25.8, name, size=11.2)
        d.text(x + 8.5, 22.2, what, size=10)
        d.text(x + 8.5, 18.4, f"({where})", size=9.4)
        d.arrow(x + 17.6, 22.4, x + 22.4, 22.4)
        d.arrow(x + 8.5, 15.0, x + 8.5, 8.6, color=P["orange"])
        d.box(x + 2.5, 2.4, 12, 5.8, P["bg"], ec=P["orange"])
        d.text(x + 8.5, 5.3, code, size=11)
    d.text(20.4, 11.8, "어긋나면", size=9.6, color=P["orange"], ha="left")
    d.box(88.5, 17.6, 10.5, 9.6, P["green"])
    d.text(93.7, 22.4, "밭을\n고친다", size=10.3)


diagram("20-gates", draw, w=11, h=3.4, ymax=31)
