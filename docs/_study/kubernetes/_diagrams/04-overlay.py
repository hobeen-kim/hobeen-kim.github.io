"""4장 2절: 이미지의 층은 읽기만 하고, 만들고 고치고 지운 것은 쓰기 계층에만 적힌다 (light/dark PNG)."""
from _common import diagram

COLS = (44, 65, 86)


def draw(d):
    P = d.P

    def chip(x, y, label, fc, **kw):
        d.box(x - 9.5, y, 19, 4.6, fc, lw=1.2, **kw)
        d.text(x, y + 2.3, label, size=9.5)

    # 컨테이너가 보는 모습
    d.text(3, 48.7, "memo에게 보이는 것", size=10.5, ha="left")
    chip(COLS[0], 46.4, "/memo.txt", P["bg"])
    chip(COLS[1], 46.4, "/etc/profile", P["bg"])
    d.text(COLS[2], 48.7, "(보이지 않는다)", size=9.5, color=P["dim"])

    # 쓰기 계층
    d.box(1.5, 33.9, 97, 8.6, P["blue"], ec=P["accent"], lw=2.2)
    d.text(4, 38.2, "쓰기 계층\n(memo만 쓴다)", size=10.5, ha="left")
    chip(COLS[0], 35.9, "새로 생김", P["bg"])
    chip(COLS[1], 35.9, "베껴 와서 고침", P["bg"])
    chip(COLS[2], 35.9, "가림 표시", P["bg"], ec=P["orange"])
    for x in COLS[:2]:
        d.arrow(x, 41, x, 46)

    # 이미지의 층
    d.box(1.5, 1.5, 97, 29.4, P["chip"])
    d.text(4, 28.7, "이미지의 층 (읽기만 한다)", size=10.5, ha="left")
    for y, name in ((22, "짧은 이름 16.4kB"), (17, "파이썬 46.6MB"), (12, "인증서와 시간대 2.91MB")):
        d.box(3.5, y, 93, 4.2, P["brown"], lw=1.2)
        d.text(6, y + 2.1, name, size=10, ha="left")
    d.box(3.5, 3.4, 93, 7.8, P["brown"], lw=1.2)
    d.text(6, 7.3, "알파인의 파일 9.31MB", size=10, ha="left")
    chip(COLS[1], 5, "/etc/profile", P["bg"])
    chip(COLS[2], 5, "/etc/motd", P["bg"])
    d.arrow(COLS[1], 9.9, COLS[1], 35.5)
    d.arrow(COLS[2], 9.9, COLS[2], 35.5, color=P["orange"], ls="--")


diagram("04-overlay", draw, w=11, h=6, ymax=53)
