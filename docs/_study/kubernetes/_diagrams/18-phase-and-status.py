"""18장 1절: 파드의 단계(위)와 그 안에서 벌어지는 일, 화면의 STATUS(아래) (light/dark PNG)."""
from _common import diagram

# 단계, 왼쪽 x, 폭, [(하는 일, STATUS)]
PHASES = [
    ("Pending", 1, 38, [("자리를 고른다", "Pending"), ("이미지를 받는다", "ErrImagePull")]),
    ("Running", 41, 40, [("컨테이너가 돈다", "Running"), ("죽어서 쉰다", "CrashLoopBackOff")]),
    ("Succeeded, Failed", 83, 16.5, [("모두 끝났다", "Completed, Error")]),
]
Y, H = 13, 8


def draw(d):
    P = d.P
    centers = []
    for name, x, w, steps in PHASES:
        d.box(x, 3, w, 31, P["chip"])
        d.text(x + w / 2, 30, name, size=12.5)
        sw = 13.5
        gap = (w - sw * len(steps)) / (len(steps) + 1)
        for i, (what, status) in enumerate(steps):
            sx = x + gap + i * (sw + gap)
            d.box(sx, Y, sw, H, P["blue"])
            d.text(sx + sw / 2, Y + H / 2, what, size=10)
            d.text(sx + sw / 2, 8.2, status, size=9.5, color=P["dim"])
            centers.append((sx, sx + sw))
    for i, ((_, right), (left, _)) in enumerate(zip(centers, centers[1:])):
        if i == 2:                       # 돌다가 죽고, 쉬었다가 다시 돈다
            d.arrow(right + 0.3, Y + 5.8, left - 0.3, Y + 5.8, color=P["orange"])
            d.arrow(left - 0.3, Y + 2.2, right + 0.3, Y + 2.2)
        elif i == 3:                     # 끝나는 길은 도는 중인 컨테이너에서 나온다
            mid = (centers[2][0] + centers[2][1]) / 2
            end = (centers[4][0] + centers[4][1]) / 2
            d.path([(mid, Y + H + 0.4), (mid, 25.5), (end, 25.5), (end, Y + H + 0.4)])
        else:
            d.arrow(right + 0.3, Y + H / 2, left - 0.3, Y + H / 2)


diagram("18-phase-and-status", draw, w=12, h=4.1, ymax=36)
