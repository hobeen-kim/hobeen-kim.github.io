"""14장 2절: spec은 사람이 적고, 컨트롤러는 파드를 세어 맞춘 다음 status에 적는다 (light/dark PNG)."""
from _common import diagram

PODS = [("2.0", True), ("2.0", True), ("2.0", True), ("3.0, 뜨지 못함", False)]


def draw(d):
    P = d.P
    d.box(1.5, 17, 12, 9, P["gray"])
    d.text(7.5, 21.5, "소라", size=11)

    # 오브젝트 하나 안의 두 칸
    d.box(26, 2, 29, 39, P["chip"])
    d.text(40.5, 38, "디플로이먼트 farm-api", size=10.5)
    d.box(28, 20.6, 25, 14.4, P["purple"])
    d.text(40.5, 31.4, "spec", size=11)
    d.text(40.5, 25.4, "replicas: 3\nimage: farm-api:3.0", size=9.5)
    d.box(28, 4, 25, 14.4, P["bg"])
    d.text(40.5, 14.8, "status", size=11)
    d.text(40.5, 8.8, "readyReplicas: 3\nupdatedReplicas: 1", size=9.5)

    d.box(65, 15.5, 13, 12, P["purple"])
    d.text(71.5, 21.5, "컨트롤러", size=11)

    d.box(86, 2, 13, 39, P["chip"])
    d.text(92.5, 38, "파드", size=10.5)
    for i, (tag, ok) in enumerate(PODS):
        y = 28 - i * 8
        d.box(87.5, y, 10, 6.6, P["blue"] if ok else P["bg"], ec=None if ok else P["orange"], lw=1.4 if ok else 2.2)
        d.text(92.5, y + 3.3, tag.replace(", ", "\n"), size=9.5 if ok else 8.5)

    d.arrow(11, 26.5, 27.6, 30)
    d.text(18.6, 31.6, "kubectl apply", size=9.5, color=P["dim"])
    d.arrow(27.6, 11, 11, 16.5)
    d.text(18.6, 10.4, "kubectl get", size=9.5, color=P["dim"])

    d.arrow(53.5, 27.8, 64.6, 24.4)
    d.text(60.6, 29.4, "읽는다", size=9.5, color=P["dim"])
    d.arrow(64.6, 18.6, 53.5, 11.2)
    d.text(61, 11.8, "적는다", size=9.5, color=P["dim"])

    d.arrow(78.4, 24.4, 85.6, 24.4)
    d.text(82, 28.8, "만들고\n지운다", size=9.5, color=P["dim"])
    d.arrow(85.6, 18.6, 78.4, 18.6)
    d.text(82, 15.6, "센다", size=9.5, color=P["dim"])


diagram("14-spec-status", draw, w=11, h=4.7, ymax=43)
