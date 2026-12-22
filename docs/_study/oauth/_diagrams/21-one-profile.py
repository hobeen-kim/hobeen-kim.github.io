"""CH21 4절 세 곳의 응답을 한 모양으로 바꿔 회원 표에 잇기 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.text(13, 41.6, "공급자가 준 이름", size=11)
    d.text(48, 41.6, "우리가 쓰는 한 모양", size=11)
    d.text(84, 41.6, "회원 표", size=11)
    rows = (
        (28.6, "새싹농장 인가 서버", "sub, name, email", "새싹농장", "e85895fa…", "1번"),
        (15.4, "카카오", "sub, nickname, email", "카카오", "123456789", "2번"),
        (2.2, "네이버", "response 안의\nid, name, email", "네이버", "32742776", "3번"),
    )
    for y, name, fields, iss, sub, member in rows:
        d.box(2, y, 23, 10.4, P["purple"])
        two = "\n" in fields
        d.text(13.5, y + (8 if two else 7.2), name, size=10.8)
        d.text(13.5, y + (3.6 if two else 3.2), fields, size=9.6)
        d.arrow(25.8, y + 5.2, 36.2, 20.6 + (y - 15.4) * 0.45)
    d.box(37, 8.6, 22, 24, P["blue"])
    d.text(48, 29.4, "LoginProfile", size=11)
    for i, t in enumerate(("발급자", "번호", "이름", "이메일", "이메일 확인 여부")):
        d.text(48, 25.2 - i * 3.5, t, size=10)
    d.arrow(59.8, 20.6, 67.2, 20.6)
    d.box(68, 6.6, 30, 28, P["chip"])
    for x, t in ((74.5, "발급자"), (84.5, "번호"), (94, "회원")):
        d.text(x, 31.4, t, size=10, color=P["dim"])
    for i, (_, _, _, iss, sub, member) in enumerate(rows):
        y = 22.6 - i * 7.2
        d.box(69.2, y, 27.6, 5.6, P["bg"])
        for x, t in ((74.5, iss), (84.5, sub), (94, member)):
            d.text(x, y + 2.8, t, size=9.8)


diagram("21-one-profile", draw, w=10.5, h=4.7, ymax=44)
