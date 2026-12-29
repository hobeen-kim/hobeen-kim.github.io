"""19장 5절: 멈춘 파드에 readiness와 liveness가 저마다 답하는 때 (light/dark PNG)."""
from _common import diagram

X = lambda t: 22 + t * 1.08     # 초를 가로 자리로


def bar(d, y, spans):
    P = d.P
    for a, b, label, color, ec in spans:
        d.box(X(a), y, X(b) - X(a), 5, P[color], ec=P[ec] if ec else None)
        d.text((X(a) + X(b)) / 2, y + 2.5, label, size=9.5)


def draw(d):
    P = d.P
    for y, name, sub in ((23, "요청", "readiness"), (12, "컨테이너", "liveness")):
        d.text(10, y + 3.7, name, size=11.5)
        d.text(10, y + 1, sub, size=9, color=P["dim"])
    bar(d, 23, [(0, 9, "답 없음", "bg", "orange"), (9, 62, "이 파드로는 보내지 않는다", "green", None), (62, 70, "보낸다", "blue", None)])
    bar(d, 12, [(0, 30, "세 번 물어본다", "chip", None), (30, 60, "SIGTERM을 보내고 기다린다", "chip", None),
                (60, 70, "새로 떴다", "blue", None)])
    for t, top in ((0, 28), (9, 28), (30, 17), (60, 17)):   # 아래 줄에서 갈리는 때는 윗줄의 글자를 지나지 않게 한다
        d.ax.plot([X(t), X(t)], [7.6, top], color=P["dim"], lw=1.1, ls=(0, (4, 3)), zorder=2)
        d.text(X(t), 5.4, f"{t}초", size=9.5, color=P["dim"])
    d.arrow(X(0), 7.6, X(72), 7.6, color=P["dim"], lw=1.3)


diagram("19-frozen-timeline", draw, w=11, h=3.6, ymax=32)
