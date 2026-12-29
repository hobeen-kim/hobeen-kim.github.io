"""34장 3절: 차례로 던지는 확률 1/3, 1/2, 나머지가 셋을 고르게 만든다 (light/dark PNG)."""
from _common import diagram

STEPS = [("확률 1/3", "10.244.1.63", "300번 가운데 100번", "200번이 남는다"),
         ("남은 것의 1/2", "10.244.1.68", "100번", "100번이 남는다"),
         ("나머지 모두", "10.244.2.39", "100번", None)]


def draw(d):
    P = d.P
    d.box(1, 24, 13, 9, P["gray"])
    d.text(7.5, 28.5, "연결\n300번", size=10.5)
    d.arrow(14.4, 28.5, 19.6, 28.5)
    for i, (rule, pod, got, left) in enumerate(STEPS):
        x = 20 + i * 28
        d.box(x, 23, 19, 11, P["green"])
        d.text(x + 9.5, 28.5, rule, size=11)
        d.arrow(x + 9.5, 22.6, x + 9.5, 12.4)
        d.text(x + 10.8, 17.6, got, size=9, color=P["dim"], ha="left")
        d.box(x, 2, 19, 10, P["blue"])
        d.text(x + 9.5, 7, f"farm-api\n{pod}", size=9.8)
        if left:
            d.arrow(x + 19.4, 28.5, x + 27.6, 28.5)
            d.text(x + 23.5, 35.4, left.replace("이 ", "이\n"), size=9, color=P["dim"])


diagram("34-chance", draw, w=10, h=3.9, ymax=39)
