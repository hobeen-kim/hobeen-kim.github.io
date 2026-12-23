"""CH15 1절 거래 네 건의 머클 트리: 셋째 거래를 확인하는 데 필요한 두 해시값 (light/dark PNG)."""
import hashlib

from _common import diagram

W, YMAX = 10.6, 47
RECORDS = ["농가 출하 상추 120상자", "농가 출하 오이 80상자", "운송 중 온도 13도", "마트 인수 118상자"]
XS, BW = [12.8, 37.6, 62.4, 87.2], 22.5
T_Y, H1_Y, H2_Y, R_Y = 4, 14.5, 26, 38.5


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


LEAF = [sha(r) for r in RECORDS]
PAIR = [sha(LEAF[0] + LEAF[1]), sha(LEAF[2] + LEAF[3])]
ROOT = sha(PAIR[0] + PAIR[1])
assert (LEAF[2][:8], LEAF[3][:8], PAIR[0][:8], PAIR[1][:8], ROOT[:8]) == (
    "0c590eaa", "963306b6", "cdb4bd74", "bea0de67", "96c87e0a")


def draw(d):
    P = d.P

    def node(x, y, s, color, w=14, hot=False, size=11):
        d.box(x - w / 2, y - 2.5, w, 5, P[color], ec=P["accent"] if hot else None, lw=2.8 if hot else 1.3)
        d.text(x, y, s, size=size)

    def up(x1, y1, x2, y2, hot=False):
        d.arrow(x1, y1 + 2.6, x2, y2 - 2.6, color=P["accent"] if hot else P["edge"], lw=2.4 if hot else 1.4)

    mids = [(XS[0] + XS[1]) / 2, (XS[2] + XS[3]) / 2]
    for i, x in enumerate(XS):
        node(x, T_Y, RECORDS[i], "green", w=BW, size=10.5)
        node(x, H1_Y, LEAF[i][:8], "blue", hot=i == 3)
        up(x, T_Y, x, H1_Y, hot=i == 2)
        up(x, H1_Y, mids[i // 2] + (-3 if i % 2 == 0 else 3), H2_Y, hot=i == 2)
    for i, x in enumerate(mids):
        node(x, H2_Y, PAIR[i][:8], "blue", hot=i == 0)
        up(x, H2_Y, 50 + (-3 if i == 0 else 3), R_Y, hot=i == 1)
    node(50, R_Y, ROOT[:8], "blue")
    d.text(50, R_Y + 4.6, "머클 루트 (블록에 적는다)", size=11)
    d.text(mids[0] - 8.6, H2_Y, "받을 해시값", size=10.5, color=P["accent"], ha="right")
    d.text(XS[3] + 1.6, H1_Y + 4.3, "받을 해시값", size=10.5, color=P["accent"], ha="left")


diagram("15-merkle-tree", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
