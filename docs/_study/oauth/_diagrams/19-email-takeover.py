"""CH19 4절 같은 로그인을 이메일로 찾을 때와 (iss, sub)로 찾을 때 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 11.4, 27, 20, P["brown"])
    d.text(15.5, 27.8, "공격자의 ID 토큰", size=11.5)
    for y, k, v in ((23.2, "iss", "다른 발급자"), (18.9, "sub", "fc10…"), (14.6, "email", "minji@saessak.example")):
        d.text(4.2, y, k, size=10, ha="left")
        d.text(9.8, y, v, size=10, ha="left")

    d.box(68, 24.4, 30, 14.6, P["green"], ec=P["orange"])
    d.text(83, 35.2, "회원 1번 민지", size=11.5)
    d.text(83, 28.8, "밭과 작업 기록이\n모두 열린다", size=10, color=P["orange"])
    d.box(68, 3.6, 30, 14.6, P["chip"])
    d.text(83, 14.4, "회원 2번 처음 온 사람", size=11.5)
    d.text(83, 8.4, "빈 농장에서 시작한다", size=10)

    d.arrow(29.8, 25.4, 67.2, 32.4, color=P["orange"])
    d.text(48, 33.4, "이메일로 찾으면", size=10.8, color=P["orange"])
    d.arrow(29.8, 17.4, 67.2, 10.4)
    d.text(48, 9.6, "(iss, sub)로 찾으면", size=10.8, color=P["accent"])


diagram("19-email-takeover", draw, w=10.5, h=4.3, ymax=42)
