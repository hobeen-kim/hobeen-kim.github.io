"""50장 1절: etcd에 든 것을 Git에 있는 것, 저절로 다시 생기는 것, etcd에만 있는 것으로 나눈 그림 (light/dark PNG)."""
from _common import diagram

COLS = [
    ("Git에도 있다", "green", ["디플로이먼트", "서비스", "컨피그맵"], False),
    ("저절로 다시 생긴다", "purple", ["레플리카셋, 파드", "엔드포인트슬라이스", "Lease"], False),
    ("여기에만 있다", "brown", ["명령으로 넣은 시크릿", "PV와 PVC의 짝", "명령으로 고친 것"], True),
]


def draw(d):
    P = d.P
    d.box(1, 1, 98, 34, P["chip"])
    d.text(4, 32, "etcd", size=12, ha="left")
    for i, (title, color, items, hot) in enumerate(COLS):
        x = 3.5 + i * 31.5
        d.text(x + 15, 27.2, title, size=11, color=P["orange"] if hot else P["dim"])
        for j, item in enumerate(items):
            y = 18.6 - j * 7.6
            d.box(x, y, 30, 6, P[color], ec=P["orange"] if hot else None, lw=2.2 if hot else 1.4)
            d.text(x + 15, y + 3, item, size=10.5)


diagram("50-where-to-recover", draw, w=10.5, h=3.9, ymax=36)
