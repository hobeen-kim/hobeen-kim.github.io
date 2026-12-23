"""CH31 2절 디렉터리의 이름, 아이노드, 내용이 이어지는 모습 (light/dark PNG)."""
from _common import diagram

ROWS = [("hard.txt", "3677405"), ("price.txt", "3677405"), ("soft.txt", "3677406")]


def draw(d):
    P = d.P
    d.text(18.5, 42.6, "디렉터리의 표", size=12)
    for x, w, label in ((5, 14, "이름"), (19, 13, "아이노드 번호")):
        d.box(x, 34.4, w, 5, P["chip"])
        d.text(x + w / 2, 36.9, label, size=10.5, color=P["dim"])
    ys = []
    for i, (name, num) in enumerate(ROWS):
        y = 27.4 - i * 7
        ys.append(y + 3.5)
        d.box(5, y, 14, 7, P["blue"])
        d.box(19, y, 13, 7, P["blue"])
        d.text(12, y + 3.5, name, size=12)
        d.text(25.5, y + 3.5, num, size=12)

    d.text(57, 42.6, "아이노드", size=12)
    d.box(44, 23, 26, 16.4, P["blue"], ec=P["accent"], lw=2.2)
    d.text(57, 31.2, "3677405\n보통 파일, 0644\n소유자 1000\n링크 수 2", size=11.5)
    d.box(44, 8.4, 26, 10.4, P["blue"])
    d.text(57, 13.6, "3677406\n심볼릭 링크\n링크 수 1", size=11.5)

    d.text(88, 42.6, "내용이 든 블록", size=12)
    d.box(79, 26, 19, 10.4, P["green"])
    d.text(88.5, 31.2, "모종 100개\n45000원", size=11.5)
    d.box(79, 8.4, 19, 10.4, P["green"])
    d.text(88.5, 13.6, "price.txt", size=11.5)

    d.arrow(32.3, ys[0], 43.7, 33.4)
    d.arrow(32.3, ys[1], 43.7, 29.6)
    d.arrow(32.3, ys[2], 43.7, 13.6)
    d.arrow(70.3, 31.2, 78.7, 31.2)
    d.arrow(70.3, 13.6, 78.7, 13.6)
    d.path([(88.5, 8.1), (88.5, 3.4), (1.6, 3.4), (1.6, ys[1]), (4.7, ys[1])],
           color=P["violet"], ls="--")
    d.text(45, 5.4, "적힌 경로를 따라 되돌아간다", size=10.5, color=P["violet"])


diagram("31-inode-links", draw, w=11, h=5, ymax=45.5)
