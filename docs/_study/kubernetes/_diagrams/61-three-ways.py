"""61장 3절: 네임스페이스, 가상 클러스터, 클러스터로 나눌 때 함께 쓰는 것이 어떻게 줄어드나 (light/dark PNG)."""
from _common import diagram


def node(d, x, w, names):
    """노드 하나와 그 위의 파드. x는 왼쪽, w는 폭."""
    P = d.P
    d.box(x, 3, w, 14, P["chip"])
    d.text(x + w / 2, 14.3, "노드", size=10)
    each = (w - 1.6 * (len(names) + 1)) / len(names)
    for i, name in enumerate(names):
        px = x + 1.6 + i * (each + 1.6)
        d.box(px, 4.6, each, 7, P["blue"])
        d.text(px + each / 2, 8.1, name, size=9.5)


def api(d, x, w, name):
    d.box(x, 23, w, 8.5, d.P["purple"])
    d.text(x + w / 2, 27.25, name, size=9.5)


def draw(d):
    P = d.P
    for x, title in ((1.5, "네임스페이스"), (35, "가상 클러스터"), (68.5, "클러스터")):
        d.box(x, 1, 30, 38, P["bg"])
        d.text(x + 15, 35.8, title, size=11)

    api(d, 3.5, 26, "API 서버, CRD")
    node(d, 3.5, 26, ["farm", "stats"])
    d.arrow(16.5, 22.7, 16.5, 17.4)

    # stats의 API 서버는 파드를 바깥 API 서버에 넘기고, 노드는 바깥 것을 함께 쓴다
    api(d, 37, 11, "API 서버\nCRD")
    api(d, 52, 11, "stats의\nAPI 서버\nCRD")
    node(d, 37, 26, ["farm", "stats"])
    d.arrow(51.7, 27.25, 48.3, 27.25, color=P["violet"])
    d.arrow(42.5, 22.7, 42.5, 17.4)
    d.text(50.5, 20, "파드를 넘긴다", size=9, color=P["violet"])

    api(d, 70.5, 12, "API 서버\nCRD")
    api(d, 84.5, 12, "API 서버\nCRD")
    node(d, 70.5, 12, ["farm"])
    node(d, 84.5, 12, ["stats"])
    d.arrow(76.5, 22.7, 76.5, 17.4)
    d.arrow(90.5, 22.7, 90.5, 17.4)


diagram("61-three-ways", draw, w=11, h=4.6, ymax=40)
