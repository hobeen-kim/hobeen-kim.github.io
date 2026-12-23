"""CH50 2절 WEP이 프레임 하나를 암호화하는 모습 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5


def draw(d):
    P = d.P

    def box(x, y, w, label, color, ec=None, h=6):
        d.box(x, y, w, h, P[color], ec=ec and P[ec], lw=2.4 if ec else 1.4)
        d.text(x + w / 2, y + h / 2, label, size=SIZE)

    box(1, 28, 21, "초기화 벡터 24비트", "gray", "accent")
    box(23, 28, 25, "비밀 키 40, 104비트", "gray")
    d.arrow(48.6, 31, 55.4, 31)
    box(56, 27.4, 12, "RC4", "purple", h=7.2)
    d.arrow(68.6, 31, 75.4, 31)
    box(76, 28, 23, "키스트림", "gray")

    box(56, 16.4, 19, "평문 데이터", "green")
    box(76, 16.4, 23, "CRC-32 (키 없음)", "green")
    d.path([(87.5, 27.6), (87.5, 25), (50, 25), (50, 10)])
    d.arrow(55.4, 19.4, 51.6, 19.4, style="-", lw=1.8)
    d.xor(50, 19.4)

    box(1, 1.6, 21, "초기화 벡터\n(그대로 실음)", "gray", "accent", h=7.6)
    box(23, 1.6, 76, "암호문 (데이터와 CRC-32)", "blue", h=7.6)
    d.path([(11.5, 27.4), (11.5, 10)])


diagram("50-wep-frame", draw, w=11, h=4.2, ymax=36)
