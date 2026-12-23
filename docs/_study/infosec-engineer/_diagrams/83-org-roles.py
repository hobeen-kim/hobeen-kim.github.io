"""CH83 2절 새싹농장의 정보보호 조직: 정하는 자리, 하는 자리, 확인하는 자리 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 42
TOP = [(10, "정보보호위원회", "대표, 이사, 부서장"), (33, "운영 이사", "최고책임자, 보호책임자"), (56, "자료의 소유자", "쇼핑몰팀장")]
LOW = [(20, "실무 협의체", "부서마다 한 사람"), (46, "실무 조직", "소라 (자료의 관리자)")]
W, LOW_W = 20.4, 23


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, w, h, color, name, sub, ec=None, lw=1.4):
        d.box(x, y, w, h, P[color], ec=ec, lw=lw)
        d.text(x + w / 2, y + h * 0.66, name, size=SIZE, weight="bold")
        d.text(x + w / 2, y + h * 0.29, sub, size=SIZE - 0.8)

    def fan(src, bar, xs, end):
        """src에서 내려온 줄을 bar 높이에서 갈라 xs마다 화살표로 내린다."""
        ax.plot([src[0], src[0]], [bar, src[1]], color=P["accent"], lw=1.8, zorder=3)
        ax.plot([min(xs), max(xs)], [bar, bar], color=P["accent"], lw=1.8, zorder=3)
        for x in xs:
            d.arrow(x, bar + 0.2, x, end, lw=1.8)

    # 왼쪽의 갈래
    for y, name in ((29.8, "정한다"), (6.6, "한다")):
        d.text(4.6, y, name, size=SIZE + 1, color=P["accent"], weight="bold")
    ax.plot([1, 77], [16.4, 16.4], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)

    node(32.2, 32.4, 22, 8.0, "purple", "대표", "최종 책임")
    for x, name, sub in TOP:
        node(x, 19.0, W, 8.4, "purple", name, sub)
    for x, name, sub in LOW:
        node(x, 2.4, LOW_W, 8.4, "blue", name, sub)

    fan((43.2, 32.2), 30.0, [x + W / 2 for x, _, _ in TOP], 27.6)
    fan((43.2, 18.8), 13.6, [x + LOW_W / 2 for x, _, _ in LOW], 11.0)

    # 떨어져서 확인하는 자리
    d.text(89.3, 29.8, "확인한다", size=SIZE + 1, color=P["accent"], weight="bold")
    node(80, 19.0, 18.6, 8.4, "bg", "내부감사", "경영지원팀", ec=P["accent"], lw=2.2)
    d.path([(97, 27.7), (97, 36.4), (54.8, 36.4)], color=P["orange"], ls="--", lw=1.8)
    d.text(76, 38.4, "바로 보고", size=SIZE - 0.5, color=P["orange"])


diagram("83-org-roles", draw, w=9.6, h=YMAX * 0.104, ymax=YMAX)
