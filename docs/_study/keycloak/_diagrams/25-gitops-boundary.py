"""CH25 6절 Argo CD가 맞추는 곳과 보지 못하는 곳 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 27.5, 97, 20, P["chip"])
    d.text(4, 44.4, "쿠버네티스 리소스: Argo CD가 맞춘다", size=10.8, ha="left")
    top = [
        (4, 17, "저장소\n(keycloak.yaml)", "gray"),
        (29, 14, "Argo CD", "gray"),
        (52, 18, "Keycloak 리소스\n(대수, 이미지, 주소)", "gray"),
        (80, 16, "Keycloak\nPod", "purple"),
    ]
    for x, w, label, color in top:
        d.box(x, 30.5, w, 10, P[color])
        d.text(x + w / 2, 35.5, label, size=10.2)
    d.arrow(21.6, 35.5, 28.4, 35.5)
    d.arrow(43.6, 35.5, 51.4, 35.5)
    d.arrow(70.6, 35.5, 79.4, 35.5)
    d.text(75, 37.6, "Operator", size=9.4, color=P["dim"])

    d.box(1.5, 1.5, 97, 23.5, P["chip"])
    d.text(4, 21.9, "Realm 안의 설정: Argo CD가 보지 못한다", size=10.8, ha="left")
    d.box(4, 11.4, 17, 7.4, P["gray"])
    d.text(12.5, 15.1, "저장소\n(Terraform)", size=10)
    d.box(4, 2.9, 17, 7.4, P["gray"])
    d.text(12.5, 6.6, "관리 콘솔\n(소라)", size=10)
    d.box(45, 5.6, 17, 10.4, P["purple"])
    d.text(53.5, 10.8, "Admin API", size=10.6)
    d.box(78, 5.6, 18, 10.4, P["bg"])
    d.text(87, 10.8, "DB\n(클라이언트, 역할)", size=10.2)
    d.arrow(21.6, 15.1, 44.4, 12.4)
    d.arrow(21.6, 6.6, 44.4, 9.2, color=P["orange"])
    d.arrow(62.6, 10.8, 77.4, 10.8)


diagram("25-gitops-boundary", draw, w=11, h=5.2, ymax=49)
