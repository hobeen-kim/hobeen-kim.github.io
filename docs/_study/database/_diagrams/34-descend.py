"""34장 3절: user12345를 찾아 루트, 브랜치, 리프로 내려간다. 값은 실제 인덱스 파일에서 읽은 것이다."""
from _common import diagram

CW, CH = 9.6, 5.0        # 항목 하나를 담는 칸
GAP = 3.6                # 줄임표 칸


def page(d, x, y, cells, h=CH, hot=None, size=9.5):
    """페이지 하나를 그린다. cells의 '…'은 좁은 칸이다. 칸마다 (왼쪽, 오른쪽)을 돌려준다."""
    P = d.P
    widths = [GAP if c == "…" else CW for c in cells]
    on = hot is not None
    d.box(x - 0.7, y - 0.8, sum(widths) + 1.4, h + 1.6, P["green"], ec=P["accent"] if on else None,
          lw=2.4 if on else 1.2, r=0.03)
    spans, cx = [], x
    for i, (c, w) in enumerate(zip(cells, widths)):
        if c != "…":
            d.box(cx + 0.15, y, w - 0.3, h, P["bg"], ec=P["accent"] if i == hot else None,
                  lw=2.4 if i == hot else 0.8, r=0.02)
        d.text(cx + w / 2, y + h / 2, c, size=size, color=P["dim"] if c == "…" else None)
        spans.append((cx, cx + w))
        cx += w
    return spans


def mid(span):
    return (span[0] + span[1]) / 2


def draw(d):
    P = d.P
    yr, yb, yl = 55, 36, 14
    for y, name, n in ((yr + 2.5, "루트", "1개"), (yb + 2.5, "브랜치", "3개"), (yl + 4.2, "리프", "761개")):
        d.text(0.8, y + 1.3, name, size=11.5, ha="left")
        d.text(0.8, y - 1.9, n, size=9.5, ha="left", color=P["dim"])

    root = page(d, 50, yr, ["user1", "user22630", "user8503"], hot=0)

    b1 = page(d, 12, yb, ["user1", "…", "user12293", "user123282", "user123635", "…"], hot=3)
    b2 = page(d, 67, yb, ["user22630", "…"])
    b3 = page(d, 88, yb, ["user8503", "…"])

    leaf = 8.4
    l1 = page(d, 12, yl, ["user12293\n12293", "…"], h=leaf)
    l2 = page(d, 32, yl, ["user123282\n123282", "…", "user123449\n123449", "user12345\n12345",
                          "user123450\n123450", "…"], h=leaf, hot=3)
    l3 = page(d, 85, yl, ["user123635\n123635", "…"], h=leaf)
    d.text(105, yl + leaf / 2, "…", size=14, color=P["dim"])

    # 따라간 길(굵게)과 나머지 이정표
    d.arrow(mid(root[1]), yr - 0.9, b2[0][0] + 6, yb + CH + 1.1, color=P["edge"], lw=1.2)
    d.arrow(mid(root[2]), yr - 0.9, b3[0][0] + 6, yb + CH + 1.1, color=P["edge"], lw=1.2)
    d.arrow(mid(root[0]), yr - 0.9, 34, yb + CH + 1.1, lw=2.6)
    d.arrow(mid(b1[2]), yb - 0.9, 18, yl + leaf + 1.1, color=P["edge"], lw=1.2)
    d.arrow(mid(b1[4]), yb - 0.9, 91, yl + leaf + 1.1, color=P["edge"], lw=1.2)
    d.arrow(mid(b1[3]), yb - 0.9, 56, yl + leaf + 1.1, lw=2.6)

    # 옆 리프로 가는 길
    y = yl + leaf / 2
    d.arrow(l1[-1][1] + 1.0, y, l2[0][0] - 1.0, y, color=P["edge"], style="<|-|>", lw=1.2)
    d.arrow(l2[-1][1] + 1.0, y, l3[0][0] - 1.0, y, color=P["edge"], style="<|-|>", lw=1.2)

    # 회원 번호로 테이블의 행을 찾아간다
    tx = mid(l2[3])
    d.box(tx - 17, 1.0, 34, 5.2, P["blue"])
    d.text(tx, 3.6, "회원 테이블의 12345번 행", size=10.5)
    d.arrow(tx, yl - 0.9, tx, 6.6, lw=2.6)


diagram("34-descend", draw, w=11.2, h=6.4, xmax=108, ymax=62)
