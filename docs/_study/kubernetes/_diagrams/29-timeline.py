"""29장 4절: 부하를 준 때부터 사용률과 파드 수가 바뀐 모습. 줄이는 데만 5분을 기다린다 (light/dark PNG)."""
from _common import diagram

# 실습에서 잰 값: 부하를 준 때부터 센 초와 HPA의 TARGETS
USE = [(-6, 10), (12, 4), (27, 106), (42, 182), (58, 162), (73, 74), (88, 63), (104, 57), (119, 2)]
PODS = [(-15, 1), (27, 2), (42, 3)]     # 줄어든 때는 아래 DOWN
DOWN = (408, 1)
END, LOAD = 450, 79


def draw(d):
    P = d.P
    use = d.chart("", "CPU 사용률(%)", rect=(0.08, 0.50, 0.89, 0.44), xlim=(-15, END), ylim=(0, 215),
                  xticks=[], yticks=[0, 70, 140, 210])
    x, y = zip(*USE, (END, 2))
    use.axvspan(0, LOAD, color=P["orange"], alpha=0.16, lw=0)
    use.text(LOAD / 2, 201, "부하", color=P["orange"], fontsize=10.5, ha="center", va="center")
    use.axhline(70, color=P["dim"], lw=1.1, ls=(0, (4, 3)))
    use.text(END - 4, 79, "목표 70%", color=P["dim"], fontsize=10.5, ha="right")
    use.plot(x, y, color=P["accent"], lw=2.2, marker="o", markersize=4, markevery=range(len(USE)))

    pods = d.chart("부하를 준 뒤(초)", "파드 수", rect=(0.08, 0.13, 0.89, 0.29), xlim=(-15, END), ylim=(0, 3.9),
                   xticks=[0, 60, 120, 180, 240, 300, 360, 420], yticks=[0, 1, 2, 3])
    pods.axvspan(0, LOAD, color=P["orange"], alpha=0.16, lw=0)
    x, y = zip(*PODS, DOWN, (END, DOWN[1]))
    pods.step(x, y, where="post", color=P["accent"], lw=2.4)
    last = USE[-2][0]
    pods.annotate("", xy=(last, 1.55), xytext=(DOWN[0], 1.55), arrowprops=dict(arrowstyle="<->", color=P["violet"], lw=1.6))
    pods.text((last + DOWN[0]) / 2, 1.95, f"셋을 권한 마지막 때부터 {DOWN[0] - last}초", color=P["violet"], fontsize=10.5, ha="center")


diagram("29-timeline", draw, w=11, h=5)
