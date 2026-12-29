"""15장 4절: 디플로이먼트의 칸마다 적은 이가 다르고, 서버 쪽 적용은 남의 칸을 건드리면 멈춘다 (light/dark PNG)."""
from _common import diagram

FIELDS = [(29.5, "spec.replicas: 3", "소라의 scale", "gray"),
          (17.5, "image: farm-api:2.0", "개발자의 apply", "gray"),
          (5.5, "status", "컨트롤러", "purple")]


def draw(d):
    P = d.P
    d.box(37, 2, 30, 41, P["chip"])
    d.text(52, 40, "디플로이먼트 farm-api", size=11)
    for y, field, owner, color in FIELDS:
        d.box(40, y, 24, 7.5, P["blue"])
        d.text(52, y + 3.75, field, size=10)
        d.box(2, y, 20, 7.5, P[color])
        d.text(12, y + 3.75, owner, size=10.5)
        d.arrow(22.4, y + 3.75, 39.6, y + 3.75)
        d.text(30, y + 5.7, "적었다", size=9.5, color=P["dim"])

    d.box(80, 27, 19, 12.5, P["gray"])
    d.text(89.5, 33.25, "apply --server-side\nreplicas: 2", size=10)
    d.arrow(79.6, 33.25, 64.6, 33.25, color=P["orange"], ls="--")
    d.text(73.3, 36.4, "주인이 달라\n멈춘다", size=9.5, color=P["orange"])


diagram("15-field-owners", draw, w=11, h=4.8, ymax=44.5)
