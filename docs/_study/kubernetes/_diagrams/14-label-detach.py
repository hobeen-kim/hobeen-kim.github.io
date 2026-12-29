"""14장 4절: 라벨을 바꾼 파드는 디플로이먼트와 서비스에서 모두 빠지고, 빈자리에 새 파드가 생긴다 (light/dark PNG)."""
from _common import diagram

# 본문의 출력과 같은 값: 뒷자리, 주소, 라벨의 값, 상자의 왼쪽
DETACHED = ("4hd7b", "10.244.2.78", "farm-api-debug", 2)
ATTACHED = [("f9chd", "10.244.2.77", "farm-api", 32), ("w7nk9", "10.244.1.3", "farm-api", 55),
            ("dkt6m", "10.244.1.12", "farm-api", 78)]
W = 20


def chip(d, cx, cy, value, w=17):
    d.box(cx - w / 2, cy - 2, w, 4, d.P["bg"])
    d.text(cx, cy, f"app: {value}", size=9)


def pod(d, name, ip, value, x, ec=None, lw=1.4):
    d.box(x, 18, W, 14, d.P["blue"], ec=ec, lw=lw)
    d.text(x + W / 2, 27.9, f"파드 …-{name}\n{ip}", size=9.5)
    chip(d, x + W / 2, 21.6, value)


def draw(d):
    P = d.P
    d.box(42, 41, 46, 7.5, P["purple"])
    d.text(54, 44.7, "디플로이먼트 farm-api", size=10)
    chip(d, 77.5, 44.7, "farm-api")
    d.box(42, 1.5, 46, 7.5, P["green"])
    d.text(54, 5.2, "서비스 farm-api", size=10)
    chip(d, 77.5, 5.2, "farm-api")

    pod(d, *DETACHED, ec=P["orange"], lw=2.4)
    d.text(DETACHED[3] + W / 2, 35, "라벨을 바꾼 파드", size=9.5, color=P["orange"])
    d.text(DETACHED[3] + W / 2, 14.8, "계속 돌지만 요청은 오지 않는다", size=9, color=P["dim"])
    for name, ip, value, x in ATTACHED:
        new = name == "dkt6m"
        pod(d, name, ip, value, x, ec=P["accent"] if new else None, lw=2.4 if new else 1.4)
        cx = x + W / 2
        start = 65 + (cx - 65) * 0.5
        d.arrow(start, 40.6, cx, 32.6)
        d.arrow(start, 9.4, cx, 17.4)
    d.text(93.5, 37.2, "새로 만든 파드", size=9.5, color=P["accent"])


diagram("14-label-detach", draw, w=11, h=5.4, ymax=50)
