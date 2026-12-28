"""31장 5절: 네 물음으로 테이블이 어느 정규형까지 지켰는지 가르고, 어긋난 자리에서 할 일을 고른다."""
from _common import diagram

STEPS = [("한 칸에 값이 여럿 든 곳이 있나?", "값마다 행을 나눈다", "제1정규형"),
         ("키의 일부가 키에 들지 않은 컬럼을 혼자 정하나?", "그 일부를 키로 삼아 떼어 낸다", "제2정규형"),
         ("키가 아닌 컬럼이 키가 아닌 다른 컬럼을 정하나?", "정하는 쪽을 키로 삼아 떼어 낸다", "제3정규형"),
         ("후보 키가 아닌데 다른 컬럼을 정하는 것이 남았나?", "잃는 규칙이 없으면 떼어 낸다", "BCNF")]
QX, QW, FX, FW, H, STEP = 2, 46, 64, 34, 5.0, 10.4


def draw(d):
    P, y, mx = d.P, 45.6, QX + QW / 2
    for ask, fix, level in STEPS:
        d.box(QX, y - H / 2, QW, H, P["blue"], lw=1.2)
        d.text(mx, y - 0.1, ask, size=10.5)
        d.arrow(QX + QW + 0.4, y, FX - 0.4, y, color=P["orange"], lw=1.8)
        d.text((QX + QW + FX) / 2, y + 1.5, "예", size=10, color=P["orange"])
        d.box(FX, y - H / 2, FW, H, P["brown"], lw=1.2)
        d.text(FX + FW / 2, y - 0.1, fix, size=10.5)
        d.arrow(mx, y - H / 2 - 0.3, mx, y - STEP + H / 2 + 0.3, lw=1.8)
        d.text(mx - 1.6, y - STEP / 2, "아니요", size=10, color=P["accent"], ha="right")
        d.text(mx + 1.8, y - STEP / 2, f"{level}까지 지켰다", size=10, color=P["dim"], ha="left")
        y -= STEP
    d.box(mx - 9, y - H / 2 + 0.4, 18, H - 0.8, P["gray"], ec=P["accent"], lw=1.8)
    d.text(mx, y - 0.1, "그대로 둔다", size=10.5)


diagram("31-decision", draw, w=10, h=4.9, xmax=100, ymax=49)
