"""AI에 넘긴 자료가 새는 다섯 갈래를 넣을 때, 맡긴 동안, 꺼낼 때로 나눈 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    top, h = 24.4, 6.6
    mid = top + h / 2
    d.box(9, top, 16, h, P["green"])
    d.text(17, mid, "우리 자료", size=11)
    d.box(42.5, top, 16, h, P["chip"])
    d.text(50.5, mid, "AI 서비스", size=11)
    d.box(76, top, 16, h, P["gray"])
    d.text(84, mid, "답", size=11)
    d.arrow(25.6, mid, 41.9, mid)
    d.arrow(59.1, mid, 75.4, mid)
    for cx, name in ((17, "넣을 때"), (50.5, "맡긴 동안"), (84, "꺼낼 때")):
        d.text(cx, 34.4, name, size=11.8, weight="bold")

    low, lh, bw = 1.4, 10.6, 15.6
    exits = (
        (1.2, 17, "1. 사람이\n붙여 넣는다", "회사가 모르는\n개인 계정"),
        (17.4, 17, "2. 에이전트가\n올린다", "누구나 보는\n저장소"),
        (34.6, 50.5, "3. 서비스에\n결함이 있다", "다른 이용자의\n화면"),
        (50.8, 50.5, "4. 맡은 업체가\n보관한다", "업체를 뚫은\n공격자"),
        (76.2, 84, "5. 검색이\n권한을 모른다", "볼 자격이\n없는 사람"),
    )
    for x, fx, how, where in exits:
        cx = x + bw / 2
        d.arrow(fx, top - 0.4, cx, low + lh + 0.5, color=P["orange"])
        d.box(x, low, bw, lh, P["brown"])
        d.text(cx, low + lh - 2.8, how, size=10)
        d.ax.plot([x + 2.2, x + bw - 2.2], [low + lh / 2] * 2, color=P["edge"], lw=0.8)
        d.text(cx, low + 2.7, where, size=10)


diagram("22-five-ways", draw, w=11, h=3.7, ymax=37)
