"""CH48 1절 IOS의 설정 모드. 프롬프트와 드나드는 명령 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5


def draw(d):
    P = d.P

    def room(x, y, w, name, prompt, fc, ec=None):
        d.box(x, y, w, 8.4, fc, ec=ec, lw=2.0 if ec else 1.4)
        d.text(x + w / 2, y + 5.8, name, size=SIZE)
        d.text(x + w / 2, y + 2.4, prompt, size=SIZE, color=P["accent"])

    room(1, 17.6, 17, "사용자 모드", "R1>", P["gray"])
    room(30, 17.6, 17, "특권 모드", "R1#", P["blue"])
    room(63, 17.6, 17, "전역 설정 모드", "R1(config)#", P["purple"])
    room(63, 1.0, 17, "인터페이스 모드", "R1(config-if)#", P["purple"])
    room(82, 1.0, 17, "회선 모드", "R1(config-line)#", P["purple"])

    d.arrow(18.6, 21.8, 29.4, 21.8)
    d.text(24, 24.2, "enable", size=SIZE - 0.5)
    d.arrow(47.6, 21.8, 62.4, 21.8)
    d.text(55, 24.2, "configure terminal", size=SIZE - 0.5)
    d.arrow(71.5, 17.0, 71.5, 10.0)
    d.text(70.4, 13.6, "interface Gi0/0", size=SIZE - 0.5, ha="right")
    d.path([(80.6, 21.8), (90.5, 21.8), (90.5, 9.8)])
    d.text(91.6, 13.6, "line vty\n0 4", size=SIZE - 0.5, ha="left")

    # 나오는 길
    d.path([(63, 5.2), (38.5, 5.2), (38.5, 17.0)], color=P["dim"], ls="--")
    d.text(50.6, 7.4, "end (어디서든 특권 모드로)", size=SIZE - 0.5, color=P["dim"])


diagram("48-modes", draw, w=10.6, h=2.9, ymax=27.4)
