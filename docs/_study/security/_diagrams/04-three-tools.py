"""CH4 1절 해시, 암호화, 서명이 하는 일 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    ix, iw, ox, ow, h = 12, 21, 55, 21, 8.6

    def row(y, name, before, how, after, key):
        d.text(1.5, y + h / 2, name, size=12, ha="left")
        d.box(ix, y, iw, h, P["gray"])
        d.text(ix + iw / 2, y + h / 2, before, size=10.4)
        d.box(ox, y, ow, h, P["blue"])
        d.text(ox + ow / 2, y + h / 2, after, size=10.4)
        d.arrow(ix + iw + 0.4, y + h - 2.6, ox - 0.4, y + h - 2.6)
        d.text((ix + iw + ox) / 2, y + h - 0.6, how, size=9.6)
        d.box(80.5, y, 18, h, P["purple"])
        d.text(89.5, y + h / 2, key, size=10)

    d.text(ix + iw / 2, 40.6, "넣는 것", size=10, color=P["dim"])
    d.text(ox + ow / 2, 40.6, "나오는 것", size=10, color=P["dim"])
    d.text(89.5, 40.6, "열쇠", size=10, color=P["dim"])

    y = 29.4
    row(y, "해시", "비밀번호\nsaessak1234", "계산한다", "c8acc10912e4…", "없다")
    d.text((ix + iw + ox) / 2, y + 1.9, "되돌리는 길이 없다", size=9.6, color=P["dim"])

    y = 16.0
    row(y, "암호화", "전화번호\n010-1234-5678", "열쇠로 잠근다", "뜻을 알 수 없는 글자", "잠그고 푸는\n열쇠 하나")
    d.arrow(ox - 0.4, y + 2.9, ix + iw + 0.4, y + 2.9)
    d.text((ix + iw + ox) / 2, y + 0.7, "같은 열쇠로 푼다", size=9.6)

    y = 2.6
    row(y, "서명", "갱신 파일", "개인 키로 서명한다", "갱신 파일 그대로\n+ 서명", "만드는 개인 키와\n확인하는 공개 키")
    d.text((ix + iw + ox) / 2, y + 1.9, "내용은 가리지 않는다", size=9.6, color=P["dim"])


diagram("04-three-tools", draw, w=11, h=4.3, ymax=43)
