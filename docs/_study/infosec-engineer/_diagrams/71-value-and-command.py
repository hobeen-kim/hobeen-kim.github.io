"""CH71 1절과 3절 이어 붙인 질의와 자리표를 쓴 질의를 DB가 읽는 모습 (light/dark PNG)."""
from _common import diagram

H = 6.4


def draw(d):
    P = d.P

    def cell(x, y, w, label, fc, ec=None, size=11.5):
        d.box(x, y, w, H, fc, ec=ec, lw=2.2 if ec else 1.2, r=0.01)
        d.text(x + w / 2, y + H / 2, label, size=size)

    def side(y, label):
        d.text(1, y + H / 2, label, size=11.5, color=P["dim"], ha="left")

    # 이어 붙이면
    d.text(1, 46.4, "이어 붙이면", size=12.5, ha="left", color=P["orange"])
    side(36.5, "누가 적었나")
    cell(14, 36.5, 50, "SELECT … WHERE name = '", P["blue"])
    cell(64.6, 36.5, 24, "' or 1=1 --", P["brown"], ec=P["orange"])
    cell(89.2, 36.5, 9.8, "'", P["blue"])
    d.text(39, 44.6, "우리 코드", size=11, color=P["dim"])
    d.text(76.6, 44.6, "손님이 넣은 값", size=11, color=P["dim"])
    side(26.5, "DB가 읽은 것")
    cell(14, 26.5, 53, "SELECT … WHERE name = ''", P["blue"])
    cell(67.6, 26.5, 15, "or 1=1", P["brown"], ec=P["orange"])
    cell(83.2, 26.5, 15.8, "-- '", P["gray"])
    d.text(40, 24.4, "명령", size=11, color=P["dim"])
    d.text(75.1, 24.4, "이것도 명령", size=11, color=P["orange"])
    d.text(91.1, 24.4, "주석", size=11, color=P["dim"])

    # 따로 보내면
    d.text(1, 17.4, "따로 보내면", size=12.5, ha="left", color=P["accent"])
    side(6.5, "DB가 읽은 것")
    cell(14, 6.5, 50, "SELECT … WHERE name = ?", P["blue"], ec=P["accent"])
    cell(75, 6.5, 24, "' or 1=1 --", P["gray"])
    d.arrow(74.6, 6.5 + H / 2, 64.6, 6.5 + H / 2)
    d.text(39, 4.4, "명령은 여기서 정해졌다", size=11, color=P["dim"])
    d.text(87, 4.4, "견줄 글자일 뿐이다", size=11, color=P["dim"])


diagram("71-value-and-command", draw, w=11, h=5.4, ymax=49)
