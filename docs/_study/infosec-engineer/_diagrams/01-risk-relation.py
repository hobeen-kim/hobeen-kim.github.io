"""CH01 4절 자산, 위협, 취약점, 위험, 대책의 관계 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 45
W, H = 25, 9.6


def draw(d):
    P = d.P

    def node(x, y, name, what, color, ec=None, w=W):
        d.box(x, y, w, H, P[color], ec=P[ec] if ec else None, lw=1.8 if ec else 1.4)
        d.text(x + w / 2, y + 6.5, name, size=SIZE + 1, weight="bold")
        d.text(x + w / 2, y + 3.0, what, size=SIZE - 1)

    node(1.5, 17.6, "위협", "비밀번호를 넣어 보는 공격자", "brown")
    node(37.5, 17.6, "취약점", "함께 쓰는 admin 비밀번호", "chip", ec="orange")
    node(73.5, 17.6, "자산", "회원 명단 4,210명", "green")
    node(37.5, 34.0, "대책", "개인별 계정, 휴대폰 확인", "bg", ec="accent")
    node(26.5, 1.2, "위험", "명단이 새어 나갈 가능성과 피해의 크기", "gray", w=47)

    d.arrow(27.0, 22.4, 37.0, 22.4, color=P["orange"])
    d.text(32.0, 24.6, "파고든다", size=SIZE - 1, color=P["orange"])
    d.arrow(63.0, 22.4, 73.0, 22.4, color=P["orange"])
    d.text(68.0, 24.6, "해친다", size=SIZE - 1, color=P["orange"])
    d.arrow(50, 33.6, 50, 27.8)
    d.text(51.4, 30.7, "줄인다", size=SIZE - 1, color=P["accent"], ha="left")

    # 셋이 만나야 위험이 된다
    for x1, x2 in ((14, 34), (50, 50), (86, 66)):
        d.arrow(x1, 17.2, x2, 11.4, color=P["dim"], lw=1.4, ls="--")
    d.text(76.5, 7.6, "셋이 이어질 때\n생긴다", size=SIZE - 1, color=P["dim"], ha="left")


diagram("01-risk-relation", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
