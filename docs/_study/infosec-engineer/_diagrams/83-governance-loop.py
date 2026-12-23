"""CH83 1절 거버넌스와 관리: 지시, 감시, 평가, 소통 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 36
STEPS = ("계획", "실행", "점검", "개선")


def draw(d):
    P = d.P
    # 위: 거버넌스
    d.box(1.5, 23.6, 64, 11, P["purple"])
    d.text(4.0, 31.6, "거버넌스", size=SIZE + 1, weight="bold", ha="left")
    d.text(4.0, 28.6, "이사회, 최고경영진", size=SIZE - 0.5, ha="left")
    d.text(4.0, 25.8, "(새싹농장은 대표)", size=SIZE - 0.5, ha="left")
    d.box(40, 25.6, 22, 7, P["bg"], ec=P["accent"])
    d.text(51, 30.3, "평가", size=SIZE + 1, color=P["accent"], weight="bold")
    d.text(51, 27.6, "고칠 곳을 정한다", size=SIZE - 0.5)

    # 아래: 관리
    d.box(1.5, 1.4, 64, 12, P["blue"])
    d.text(4.0, 11.0, "관리", size=SIZE + 1, weight="bold", ha="left")
    d.text(12.5, 11.0, "책임자, 실무자", size=SIZE - 0.5, ha="left")
    for i, name in enumerate(STEPS):
        x = 4.0 + i * 15.4
        d.box(x, 4.6, 11.6, 4.2, P["bg"])
        d.text(x + 5.8, 6.7, name, size=SIZE)
        if i < len(STEPS) - 1:
            d.arrow(x + 11.8, 6.7, x + 15.2, 6.7, color=P["dim"], lw=1.4)
    d.path([(56.0, 4.3), (56.0, 2.7), (9.8, 2.7), (9.8, 4.4)], color=P["dim"], lw=1.4)

    # 지시와 감시
    d.arrow(18, 23.2, 18, 13.8, lw=2.2)
    d.text(20, 19.9, "지시", size=SIZE + 1, color=P["accent"], weight="bold", ha="left")
    d.text(20, 17.1, "목표, 예산, 사람", size=SIZE - 0.5, ha="left")
    d.arrow(47, 13.8, 47, 23.2, lw=2.2)
    d.text(49, 19.9, "감시", size=SIZE + 1, color=P["accent"], weight="bold", ha="left")
    d.text(49, 17.1, "성과 보고", size=SIZE - 0.5, ha="left")

    # 소통
    d.box(81.5, 23.6, 17, 11, P["gray"])
    d.text(90, 31.6, "이해관계자", size=SIZE, weight="bold")
    d.text(90, 27.3, "회원, 거래처,\n감독기관", size=SIZE - 0.5)
    d.arrow(66, 29.1, 81, 29.1, lw=2.2, style="<|-|>")
    d.text(73.5, 31.4, "소통", size=SIZE + 1, color=P["accent"], weight="bold")


diagram("83-governance-loop", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
