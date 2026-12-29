"""16장 2절: 디플로이먼트에서 컨테이너까지. 저마다 API 서버에 적힌 것을 보고 다음 것을 적는다 (light/dark PNG)."""
from _common import diagram

W = 18
# API 서버에 적힌 것: 가운데 x, 글자, 색
STORED = [
    (12.5, "디플로이먼트\n파드 셋", "purple"),
    (37.2, "레플리카셋\n파드 셋", "purple"),
    (61.9, "파드\n노드는 빈칸", "blue"),
    (86.6, "파드\nsaessak-worker2", "blue"),
]
# 일하는 쪽: 가운데 x, 글자. 앞의 것을 보고 뒤의 것을 적는다
ACTORS = [
    (24.8, "디플로이먼트\n컨트롤러"),
    (49.5, "레플리카셋\n컨트롤러"),
    (74.2, "스케줄러"),
]


def draw(d):
    P = d.P
    d.box(1.5, 29, 97, 17, P["bg"], ec=P["edge"])
    d.text(3.5, 43.6, "API 서버에 적힌 것", size=10.5, ha="left")
    for cx, label, color in STORED:
        d.box(cx - W / 2, 31, W, 9.5, P[color])
        d.text(cx, 35.7, label, size=10)

    for i, (cx, label) in enumerate(ACTORS):
        d.box(cx - 7.5, 13, 15, 8.5, P["purple"])
        d.text(cx, 17.2, label, size=10)
        d.arrow(STORED[i][0] + 3, 30.6, cx - 4, 21.9, color=P["dim"], ls="--", lw=1.5)
        d.arrow(cx + 4, 21.9, STORED[i + 1][0] - 3, 30.6)
    d.text(13.4, 25.5, "본다", size=9.5, color=P["dim"])
    d.text(35.6, 25.5, "적는다", size=9.5, color=P["accent"])

    d.box(84.5, 13, 14, 8.5, P["chip"])
    d.text(91.5, 17.2, "그 노드의\nkubelet", size=10)
    d.arrow(89.6, 30.6, 91.2, 21.9, color=P["dim"], ls="--", lw=1.5)
    d.box(84.5, 1.5, 14, 6.5, P["blue"])
    d.text(91.5, 4.8, "컨테이너", size=10)
    d.arrow(91.5, 12.6, 91.5, 8.4)
    d.text(87.6, 10.6, "띄운다", size=9.5, color=P["accent"])


diagram("16-controller-chain", draw, w=11, h=5.2, ymax=47.3)
