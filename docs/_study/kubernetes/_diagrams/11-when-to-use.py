"""11장 5절: 쿠버네티스를 쓸지 묻는 세 가지 물음과 그 답 (light/dark PNG)."""
from _common import diagram

ASK = [
    (1.5, "서버 한 대로 충분하고\n가끔 멈춰도 되는가"),
    (28, "앱이 한두 개인가"),
    (54.5, "쿠버네티스를\n돌볼 사람이 있는가"),
]
W, H = 20, 9.5


def draw(d):
    P = d.P
    for x, q in ASK:
        d.box(x, 19, W, H, P["chip"], ec=P["accent"])
        d.text(x + W / 2, 19 + H / 2, q, size=10)
    d.box(81, 19, 17.5, H, P["purple"])
    d.text(89.8, 19 + H / 2, "쿠버네티스\n(관리형부터)", size=10)
    d.box(1.5, 2, W, H, P["blue"])
    d.text(11.5, 2 + H / 2, "컴포즈와 백업", size=10)
    d.box(28, 2, 46.5, H, P["green"])
    d.text(51.3, 2 + H / 2, "관리형 컨테이너\n(ECS와 Fargate, Cloud Run)", size=10)

    for x1, x2, label in ((21.9, 27.7, "아니요"), (48.4, 54.2, "아니요"), (74.9, 80.7, "예")):
        d.arrow(x1, 23.7, x2, 23.7)
        d.text((x1 + x2) / 2 - 0.3, 26.1, label, size=9.5, color=P["dim"])
    for x, label in ((11.5, "예"), (38, "예"), (64.5, "아니요")):
        d.arrow(x, 18.6, x, 12)
        d.text(x + 1.2, 15.4, label, size=9.5, color=P["dim"], ha="left")


diagram("11-when-to-use", draw, w=11, h=3.35, ymax=30.5)
