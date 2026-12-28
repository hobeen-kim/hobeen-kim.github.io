"""22장 1절: 괄호로 겹쳐 적은 쿼리와 WITH로 늘어놓은 쿼리에서 일하는 순서가 적힌 자리 (light/dark PNG)."""
from _common import badge, diagram

STEPS = ["회원마다 금액을 더한다", "등급을 매긴다", "등급마다 센다"]


def draw(d):
    P = d.P
    top = 31.0

    # 왼쪽: 괄호 안의 괄호. 먼저 할 일이 가장 안쪽에 있다
    d.text(2, top + 1.6, "괄호로 적으면", size=10.5, ha="left")
    shades = [P["gray"], P["chip"], P["blue"]]
    for k in range(3):
        x, y = 2 + 4 * k, 2 + 3.2 * k
        w, h = 42 - 8 * k, 28 - 9.6 * k
        d.box(x, y, w, h, shades[k], r=0.02)
        step = 2 - k
        d.text(x + 5.2, y + h - 3.3, STEPS[step], size=10.5, ha="left")
        badge(d, x + 2.8, y + h - 3.2, step + 1)

    # 오른쪽: 이름을 붙여 차례로. 위에서 아래로 읽는다
    x, w, h = 56, 42, 7.2
    d.text(x, top + 1.6, "WITH로 적으면", size=10.5, ha="left")
    names = ["spent", "graded", "마지막 SELECT"]
    fills = [P["blue"], P["chip"], P["gray"]]
    for k in range(3):
        y = top - 1 - h - k * (h + 3.2)
        d.box(x, y, w, h, fills[k], r=0.02)
        badge(d, x + 2.8, y + h / 2, k + 1)
        d.text(x + 5.2, y + h / 2, STEPS[k], size=10.5, ha="left")
        d.text(x + w - 1.6, y + h / 2, names[k], size=9.5, color=P["dim"], ha="right")
        if k < 2:
            d.arrow(x + w / 2, y - 0.2, x + w / 2, y - 3.0, lw=1.6)


diagram("22-read-order", draw, w=10, h=3.4, xmax=100, ymax=34)
