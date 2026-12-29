"""30장 5절: 네 도구가 저마다 보는 것과 바꾸는 것 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("CPU 사용률", "HPA", "파드의 수", "blue"),
    ("밀린 일, 시각", "KEDA", "파드의 수 (0까지)", "blue"),
    ("며칠 동안 쓴 양", "VPA", "파드의 크기", "blue"),
    ("앉지 못한 파드", "Cluster Autoscaler\nKarpenter", "노드의 수", "chip"),
]


def draw(d):
    P = d.P
    for x, name in ((14.5, "보는 것"), (50, "도구"), (85, "바꾸는 것")):
        d.text(x, 44.6, name, size=11, color=P["dim"])
    ys = [35.5, 25.7, 15.9, 3]
    for (see, tool, change, color), y in zip(ROWS, ys):
        d.box(3, y, 23, 6.8, P["gray"])
        d.text(14.5, y + 3.4, see, size=10.5)
        d.box(38, y, 24, 6.8, P["purple"])
        d.text(50, y + 3.4, tool, size=10.5)
        d.box(74, y, 22, 6.8, P[color])
        d.text(85, y + 3.4, change, size=10.5)
        d.arrow(26.4, y + 3.4, 37.6, y + 3.4, color=P["dim"], ls="--", lw=1.5)
        d.arrow(62.4, y + 3.4, 73.6, y + 3.4)
    d.path([(96.4, 38.9), (98.7, 38.9), (98.7, 12.4), (14.5, 12.4), (14.5, 10.2)], color=P["orange"], ls="--", lw=1.5)
    d.path([(96.4, 29.1), (98.7, 29.1)], color=P["orange"], ls="--", lw=1.5, head=False)
    d.text(45, 13.9, "늘린 파드가 앉을 자리가 없으면", size=9.5, color=P["orange"])


diagram("30-four-scalers", draw, w=11, h=5.2, ymax=47)
