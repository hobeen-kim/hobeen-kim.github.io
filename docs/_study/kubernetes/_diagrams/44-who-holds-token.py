"""44장 3절: 적지 않으면 모든 파드가 default의 토큰을 들고, 끄고 나면 API를 부르는 파드만 제 토큰을 든다 (light/dark PNG)."""
from _common import diagram

PODS = ["farm-api", "farm-web", "job-report"]


def panel(d, x, title, tokens):
    P = d.P
    d.box(x, 1.5, 46, 34, P["chip"])
    d.text(x + 23, 32.4, title, size=11)
    for i, (pod, token) in enumerate(zip(PODS, tokens)):
        y = 21.6 - i * 9.4
        d.box(x + 2.5, y, 41, 7.4, P["blue"])
        d.text(x + 11.5, y + 3.7, f"파드 {pod}", size=10)
        if token:
            hot = token == "job-report"
            d.box(x + 21.5, y + 1.3, 20, 4.8, P["bg"], ec=P["accent"] if hot else P["orange"])
            d.text(x + 31.5, y + 3.7, f"토큰: {token}", size=9.5)
        else:
            d.text(x + 31.5, y + 3.7, "토큰 없음", size=9.5, color=P["dim"])


def draw(d):
    panel(d, 1.5, "아무것도 적지 않았을 때", ["default"] * 3)
    panel(d, 52.5, "계정을 나누고 끈 뒤", [None, None, "job-report"])
    d.arrow(48, 18.5, 52, 18.5)


diagram("44-who-holds-token", draw, w=11, h=4.1, ymax=37)
