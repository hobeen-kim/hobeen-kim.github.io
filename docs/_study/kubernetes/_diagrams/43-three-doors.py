"""43장 1절: 요청은 인증, 인가, 어드미션을 차례로 지나고, 읽는 요청은 어드미션을 지나지 않는다 (light/dark PNG)."""
from _common import diagram

DOORS = [
    ("인증", "누가 보냈나", "401", "알아볼 수 없는 신분증"),
    ("인가", "이 일을 해도 되나", "403", "허락한 적 없는 일"),
    ("어드미션", "이 내용으로 저장해도 되나", "거절", "막은 까닭을 적어 돌려준다"),
]


def draw(d):
    P = d.P
    d.box(17.5, 13, 65.5, 24.5, P["chip"])
    d.text(19.5, 34.8, "API 서버", size=11, ha="left")

    d.box(1.5, 18, 11.5, 9, P["gray"])
    d.text(7.25, 22.5, "요청", size=11)
    d.box(87, 18, 11.5, 9, P["purple"])
    d.text(92.75, 22.5, "etcd", size=11)

    xs = [20, 41.75, 63.5]
    for x, (name, ask, code, why) in zip(xs, DOORS):
        d.box(x, 17, 17, 11, P["purple"])
        d.text(x + 8.5, 24.6, name, size=11.5)
        d.text(x + 8.5, 20.4, ask, size=9.5)
        d.arrow(x + 8.5, 16.6, x + 8.5, 8.2, color=P["orange"])
        d.text(x + 8.5, 5.9, code, size=11, color=P["orange"])
        d.text(x + 8.5, 2.6, why, size=9.5, color=P["dim"])

    for x1, x2 in ((13.4, 19.6), (37.4, 41.35), (59.15, 63.1), (80.9, 86.6)):
        d.arrow(x1, 22.5, x2, 22.5)

    # 읽는 요청은 인가를 지나 어드미션을 건너뛴다
    d.path([(50.25, 28.4), (50.25, 41), (92.75, 41), (92.75, 27.4)], ls="--")
    d.text(71.5, 43.2, "읽는 요청 (get, list, watch)", size=9.5, color=P["accent"])


diagram("43-three-doors", draw, w=11.5, h=5.2, ymax=45.2)
