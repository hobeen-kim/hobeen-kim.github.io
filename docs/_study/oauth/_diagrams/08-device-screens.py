"""CH08 4절 단말기의 화면과 휴대폰의 화면 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def button(x, y, w, label, on=True):
        d.box(x, y, w, 3.8, P["accent"] if on else P["bg"], ec=P["accent"], lw=1.2, r=0.02)
        d.text(x + w / 2, y + 1.9, label, size=9.8, color=P["bg"] if on else P["text"])

    def field(x, y, w, value):
        d.box(x, y, w, 3.8, P["bg"], ec=P["edge"], lw=1.0, r=0.01)
        d.text(x + 1.0, y + 1.8, value, size=9.8, ha="left")

    # 단말기: 두꺼운 테두리 안에 작은 화면
    d.box(1, 6.4, 33, 28.6, P["blue"], lw=1.8, r=0.05)
    d.box(2.8, 11.8, 29.4, 21.4, P["bg"], lw=1.2, r=0.02)
    d.text(17.5, 30.0, "휴대폰으로 이 주소를 열고", size=10.2)
    d.text(17.5, 26.6, "auth.saessak.example/device", size=10.6, color=P["accent"])
    d.text(17.5, 22.2, "이 코드를 넣으세요", size=10.2)
    d.text(17.5, 16.6, "HMUG-IPUJ", size=19, weight="bold")
    for i in range(4):
        d.box(6.1 + i * 6.2, 8.0, 4.4, 2.2, P["gray"], lw=1.0, r=0.02)
    d.text(17.5, 3.2, "트랙터 단말기", size=11)

    # 두 기기를 잇는 것은 사람뿐이다
    d.arrow(34.8, 20.6, 43.6, 20.6, color=P["orange"], ls="--")
    d.text(39.2, 26.0, "민지가 보고\n옮겨 친다", size=10, color=P["orange"])

    # 휴대폰: 화면 셋
    for x, title in ((44.4, "코드 입력"), (63.6, "로그인"), (82.8, "동의")):
        d.box(x, 6.4, 16.2, 28.6, P["gray"], lw=1.8, r=0.08)
        d.box(x + 0.9, 8.4, 14.4, 24.6, P["chip"], lw=0.8, r=0.03)
        d.text(x + 8.1, 30.0, title, size=11)
    field(46.3, 20.6, 12.4, "HMUG-IPUJ")
    button(46.3, 10.6, 12.4, "제출")
    field(65.5, 23.2, 12.4, "minji")
    field(65.5, 17.8, 12.4, "* * * *")
    button(65.5, 10.6, 12.4, "로그인")
    d.text(90.9, 21.8, "트랙터 단말기에\n밭 정보를\n보여 줄까요?", size=9.8)
    button(84.2, 10.6, 5.6, "예")
    button(91.0, 10.6, 6.6, "아니오", on=False)
    for x in (60.9, 80.1):
        d.arrow(x, 20.6, x + 2.5, 20.6, lw=1.6)
    d.text(71.7, 3.2, "민지의 휴대폰", size=11)


diagram("08-device-screens", draw, w=9.8, h=4.1, ymax=36.5)
