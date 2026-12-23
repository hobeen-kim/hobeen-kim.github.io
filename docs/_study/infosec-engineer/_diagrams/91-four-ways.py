"""CH91 4절 회원 정보가 새싹농장 밖으로 나가는 네 길 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 58
# (받는 곳, 하는 일, 길의 이름, 정보주체에게 할 일, 색)
WAYS = [
    ("택배 회사", "새싹농장의 모종을 나른다", "처리 위탁", "공개한다", None),
    ("농기계 회사", "자기 트랙터를 알린다", "제3자 제공", "동의를 받는다", "orange"),
    ("사업을 산 회사", "하던 거래를 이어받는다", "영업양도", "미리 알린다", None),
    ("해외 클라우드", "상담 내용을 저장한다", "국외 이전", "다섯 근거 가운데 하나", None),
]
YS = [45.6, 32.4, 19.2, 2.0]
H = 10.0


def draw(d):
    P = d.P
    d.box(1.5, 21.6, 20, 21.6, P["green"])
    d.text(11.5, 34.8, "새싹농장", size=SIZE + 1, weight="bold")
    d.text(11.5, 29.4, "회원 정보", size=SIZE)

    # 넷째 길만 국경을 넘는다
    d.ax.plot([26, 99], [15.6, 15.6], color=P["dim"], lw=1.4, ls=(0, (5, 4)), zorder=1)
    d.text(98.6, 17.2, "국경", size=SIZE, color=P["dim"], ha="right")

    trunk = 27.0
    d.ax.plot([21.9, trunk], [32.4 + H / 2 - 5.0, 32.4 + H / 2 - 5.0], color=P["accent"], lw=1.8, zorder=4)
    d.ax.plot([trunk, trunk], [YS[3] + H / 2, YS[0] + H / 2], color=P["accent"], lw=1.8, zorder=4)
    for (who, what, name, todo, color), y in zip(WAYS, YS):
        mid = y + H / 2
        ink = P[color] if color else P["accent"]
        d.arrow(trunk, mid, 65.0, mid, color=ink)
        d.text(46.0, mid + 2.2, name, size=SIZE + 0.5, weight="bold")
        d.text(46.0, mid - 2.4, todo, size=SIZE, color=ink)
        d.box(65.6, y, 32.6, H, P["chip"])
        d.text(81.9, mid + 1.9, who, size=SIZE + 0.5, weight="bold")
        d.text(81.9, mid - 2.0, what, size=SIZE - 0.5)


diagram("91-four-ways", draw, w=9.2, h=YMAX * 0.1, ymax=YMAX)
