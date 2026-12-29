"""52장 2절: 컨트롤 플레인은 AWS 쪽에, 노드는 새싹농장의 VPC에 있고 ENI가 둘을 잇는다 (light/dark PNG)."""
from _common import diagram

# 서브넷: 이름, 왼쪽 x, 폭
SUBNETS = [("가용 영역 a의 서브넷", 42, 27), ("가용 영역 b의 서브넷", 71, 27)]


def draw(d):
    P = d.P
    # AWS가 돌보는 쪽
    d.box(22, 37.5, 77, 15, P["bg"], ec=P["edge"])
    d.text(24, 50, "AWS가 돌보는 쪽", size=11, ha="left")
    d.box(42, 39.8, 17, 8, P["purple"])
    d.text(50.5, 43.8, "API 서버\n(둘 이상)", size=10)
    d.box(62.5, 39.8, 17, 8, P["purple"])
    d.text(71, 43.8, "컨트롤러 매니저\n스케줄러", size=10)
    d.box(83, 39.8, 13.5, 8, P["purple"])
    d.text(89.75, 43.8, "etcd\n(셋)", size=10)
    d.arrow(62.3, 43.8, 59.4, 43.8)
    d.path([(50.5, 48.2), (50.5, 49.8), (89.75, 49.8), (89.75, 48.2)])

    # 새싹농장의 VPC
    d.box(22, 1.5, 77, 32, P["bg"], ec=P["edge"])
    d.text(24, 31, "새싹농장의 VPC", size=11, ha="left")
    for name, x, w in SUBNETS:
        d.box(x, 10.8, w, 21, P["chip"])
        d.text(x + 1.4, 29.4, name, size=9.5, ha="left")
        d.box(x + w - 8.6, 27.6, 7.2, 3.4, P["green"])
        d.text(x + w - 5, 29.3, "ENI", size=9.5)
        d.box(x + 1.4, 12, w - 2.8, 13.6, P["bg"])
        d.text(x + w / 2, 23.2, "노드 (t3.medium)", size=9.5)
        for i, pod in enumerate(("farm-web", "farm-api")):
            px = x + 2.8 + i * 11.2
            d.box(px, 13.4, 10.2, 7, P["blue"])
            d.text(px + 5.1, 16.9, pod, size=9.5)

    # 로드밸런서는 두 서브넷에 걸친다
    d.box(42, 3.2, 56, 4.6, P["green"])
    d.text(70, 5.5, "로드밸런서 (ALB)", size=10)
    for _, x, _ in SUBNETS:
        d.arrow(x + 7.9, 8.1, x + 7.9, 13.1)

    # 사람
    d.box(1.5, 39.8, 15.5, 8, P["gray"])
    d.text(9.25, 43.8, "소라의\nkubectl", size=10)
    d.arrow(17.4, 43.8, 41.7, 43.8)
    d.text(29.8, 45.8, "클러스터의 주소", size=9, color=P["dim"])
    d.box(1.5, 1.5, 15.5, 8, P["gray"])
    d.text(9.25, 5.5, "손님\n(민지)", size=10)
    d.arrow(17.4, 5.5, 41.7, 5.5)

    # ENI가 두 쪽을 잇는다
    d.arrow(49, 39.5, 64, 31.3, style="<|-|>")
    d.arrow(55, 39.5, 92.6, 31.3, style="<|-|>")
    d.text(41, 35.5, "logs, exec은 이 길로 간다", size=9, color=P["dim"])


diagram("52-eks-map", draw, w=11.5, h=6.2, ymax=54)
