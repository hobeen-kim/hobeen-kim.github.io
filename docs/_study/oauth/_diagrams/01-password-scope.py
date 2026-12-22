"""CH01 3절 비밀번호로 열리는 일과 수확일지에 필요한 일 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 15.5, 17, 11, P["blue"])
    d.text(10.5, 21, "수확일지", size=11.5)
    d.arrow(19.6, 21, 34.4, 21, color=P["orange"], lw=2.2)
    d.text(27, 25.2, "민지의\n비밀번호", size=10.5)

    d.box(35, 2, 63, 38, P["chip"])
    d.text(66.5, 36.4, "새싹농장의 민지 계정", size=11.5)

    d.text(46.5, 31.6, "필요한 일", size=10.5, color=P["accent"])
    d.box(38, 5, 17, 24, P["green"], ec=P["accent"], lw=2.4)
    d.text(46.5, 17, "작업 기록\n보기", size=11)

    d.text(77.5, 31.6, "필요 없는데 함께 열린 일", size=10.5, color=P["orange"])
    tiles = [["작업 기록 지우기", "밭 정보 고치기"],
             ["작업자 내보내기", "연락처 보기"],
             ["비밀번호 바꾸기", "탈퇴하기"]]
    for r, row in enumerate(tiles):
        for c, label in enumerate(row):
            x, y = 59 + c * 19, 22 - r * 8.5
            d.box(x, y, 18, 7, P["bg"], ec=P["orange"])
            d.text(x + 9, y + 3.5, label, size=10.5)


diagram("01-password-scope", draw, w=10.5, h=4.4, ymax=42)
