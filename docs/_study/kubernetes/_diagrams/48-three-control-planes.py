"""48장 5절: 앞에 둔 주소 하나 뒤에 컨트롤 플레인 셋이 서고 etcd끼리 이어진 모습 (light/dark PNG)."""
from _common import diagram

XS = (3, 36, 69)


def draw(d):
    P = d.P
    d.box(12, 47.5, 22, 6, P["gray"])
    d.text(23, 50.5, "소라 (kubectl)", size=10.5)
    d.box(66, 47.5, 22, 6, P["chip"])
    d.text(77, 50.5, "워커 노드의 kubelet", size=10.5)
    d.box(28, 36.5, 44, 6.4, P["green"], ec=P["accent"], lw=2)
    d.text(50, 39.7, "로드밸런서  k8s-api.saessak.example:6443", size=10.5)
    d.arrow(23, 47.2, 38, 43.3)
    d.arrow(77, 47.2, 62, 43.3)
    for i, x in enumerate(XS):
        d.box(x, 2, 28, 28.5, P["chip"])
        d.text(x + 26.6, 28, f"cp-{i + 1}", size=10.5, ha="right")
        d.box(x + 2, 19.5, 24, 5.6, P["purple"])
        d.text(x + 14, 22.3, "API 서버", size=10.5)
        lead = i == 0
        d.box(x + 2, 11.8, 24, 5.6, P["purple"] if lead else P["bg"])
        d.text(x + 14, 14.6, "스케줄러, 컨트롤러 매니저", size=9, color=None if lead else P["dim"])
        d.box(x + 2, 4.1, 24, 5.6, P["brown"])
        d.text(x + 14, 6.9, "etcd", size=10.5)
        d.arrow(50 + (i - 1) * 12, 36.2, x + 14, 25.5)
    for x in XS[:2]:
        d.arrow(x + 26.3, 6.9, x + 34.7, 6.9, style="<|-|>")


diagram("48-three-control-planes", draw, w=11, h=6, ymax=55)
