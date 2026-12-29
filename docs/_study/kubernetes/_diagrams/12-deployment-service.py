"""12장 3절: 디플로이먼트는 파드 셋을 만들고 서비스는 요청을 넘긴다. 둘 다 같은 라벨로 파드를 찾는다 (light/dark PNG)."""
from _common import diagram

LABEL = "app: farm-api"
# 본문의 `kubectl get pods -o wide`와 같은 값: 노드 이름, 상자의 왼쪽과 폭, 이름을 적을 쪽, 파드(뒷자리, 주소, 가운데 x)
NODES = [
    ("saessak-worker", 3, 57, "left", [("htq7g", "10.244.2.31", 17.5), ("w2ds2", "10.244.2.32", 45.5)]),
    ("saessak-worker2", 67, 30, "right", [("kfgvx", "10.244.1.162", 82)]),
]


def label_chip(d, cx, cy):
    d.box(cx - 8, cy - 2, 16, 4, d.P["bg"])
    d.text(cx, cy, LABEL, size=9)


def draw(d):
    P = d.P
    d.box(27, 49, 46, 8.5, P["purple"])
    d.text(39.5, 53.2, "디플로이먼트 farm-api\n파드 셋", size=10)
    label_chip(d, 63, 53.2)

    d.box(27, 2, 46, 8.5, P["green"])
    d.text(39.5, 6.2, "서비스 farm-api\n10.96.91.157", size=10)
    label_chip(d, 63, 6.2)

    d.box(3, 2, 17, 8.5, P["gray"])
    d.text(11.5, 6.2, "요청\nhttp://farm-api", size=10)
    d.arrow(20.4, 6.2, 26.7, 6.2)

    for name, x, w, side, pods in NODES:
        d.box(x, 19, w, 21.5, P["chip"])
        d.text(x + 2 if side == "left" else x + w - 2, 38, name, size=10, ha=side)
        for pod, ip, cx in pods:
            d.box(cx - 12.5, 21.3, 25, 14, P["blue"])
            d.text(cx, 31.2, f"파드 …-{pod}\n{ip}", size=9.5)
            label_chip(d, cx, 24.8)
            start = 50 + (cx - 50) * 0.4
            d.arrow(start, 48.7, cx, 35.7)      # 디플로이먼트가 만든다
            d.arrow(start, 10.8, cx, 20.9)      # 서비스가 넘긴다

    d.text(22, 45.6, "만들고 수를 지킨다", size=9.5, color=P["dim"])
    d.text(22, 13.6, "하나를 골라 넘긴다", size=9.5, color=P["dim"])


diagram("12-deployment-service", draw, w=10, h=5.95, ymax=59.5)
