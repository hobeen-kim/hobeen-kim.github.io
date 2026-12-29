"""14장 1절: 매니페스트에 적은 것이 API 서버에서 오브젝트의 주소가 된다 (light/dark PNG)."""
from _common import diagram

# 위쪽은 매니페스트에 적은 것, 아래쪽은 주소의 조각. 폭은 주소의 조각에 맞춘다
ROWS = [
    ("디플로이먼트", [("apiVersion: apps/v1", "/apis/apps/v1"), ("기본 네임스페이스 farm", "/namespaces/farm"),
                 ("kind: Deployment", "/deployments"), ("name: farm-api", "/farm-api")]),
    ("서비스", [("apiVersion: v1", "/api/v1"), ("기본 네임스페이스 farm", "/namespaces/farm"),
             ("kind: Service", "/services"), ("name: farm-api", "/farm-api")]),
]
X0, W, GAP = 14.5, 19.6, 1.6


def draw(d):
    P = d.P
    for (title, cells), top in zip(ROWS, (32.2, 11.7)):
        color = P["purple"] if title == "디플로이먼트" else P["green"]
        d.text(6.6, top + 2.6, title, size=11)
        d.text(6.6, top - 7.4, "주소", size=10, color=P["dim"])
        for i, (field, part) in enumerate(cells):
            x = X0 + i * (W + GAP)
            from_context = field.startswith("기본")
            d.box(x, top, W, 5.2, P["bg"] if from_context else color)
            d.text(x + W / 2, top + 2.6, field, size=9.5, color=P["dim"] if from_context else P["text"])
            d.arrow(x + W / 2, top - 0.4, x + W / 2, top - 4.4)
            d.box(x, top - 10, W, 5.2, P["gray"])
            d.text(x + W / 2, top - 7.4, part, size=10)


diagram("14-object-address", draw, w=11, h=4.2, ymax=38.6)
