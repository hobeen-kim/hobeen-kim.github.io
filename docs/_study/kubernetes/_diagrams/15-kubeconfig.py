"""15장 1절: kubectl은 지금 문맥에서 출발해 클러스터와 사용자를 찾아 API 서버로 간다 (light/dark PNG)."""
from _common import diagram

ROWS = [("kind-saessak", "kind-saessak", "kind-saessak", 24.6, True),
        ("saessak-prod", "saessak-prod", "sora", 6.2, False)]
SERVERS = {"kind-saessak": "노트북의 클러스터\nhttps://127.0.0.1:55399",
           "saessak-prod": "운영 클러스터\nhttps://k8s.saessak.example:6443"}


def draw(d):
    P = d.P
    d.box(1, 23.6, 12, 9, P["gray"])
    d.text(7, 28.1, "kubectl", size=11)

    d.box(17.5, 1, 49, 44, P["chip"])
    d.text(20, 42.2, "~/.kube/config", size=11, ha="left")
    d.text(29.5, 38.6, "문맥", size=10, color=P["dim"])
    d.text(54.5, 38.6, "클러스터와 사용자", size=10, color=P["dim"])

    for ctx, cluster, user, y, current in ROWS:
        d.box(20, y, 19, 7, P["purple"] if current else P["bg"], ec=P["accent"] if current else None,
              lw=2.4 if current else 1.4)
        d.text(29.5, y + 3.5, ctx + ("\n(지금 문맥)" if current else ""), size=9.5)
        d.box(45, y + 4.6, 19, 5.4, P["gray"])
        d.text(54.5, y + 7.3, f"어디로: {cluster}", size=9.5)
        d.box(45, y - 3, 19, 5.4, P["gray"])
        d.text(54.5, y - 0.3, f"누구로: {user}", size=9.5)
        color = P["accent"] if current else P["edge"]
        d.arrow(39.4, y + 4.4, 44.6, y + 7, color=color)
        d.arrow(39.4, y + 2.6, 44.6, y, color=color)

        d.box(73.5, y + 2, 25.5, 10.6, P["purple"] if current else P["bg"])
        d.text(86.25, y + 7.3, SERVERS[cluster], size=9.5)
        d.arrow(64.4, y + 7.3, 73, y + 7.3, color=color, ls="-" if current else "--")
    d.arrow(13.4, 28.1, 19.6, 28.1)


diagram("15-kubeconfig", draw, w=11, h=5, ymax=46)
