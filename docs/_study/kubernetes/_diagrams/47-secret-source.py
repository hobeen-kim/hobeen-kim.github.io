"""47장 4절: 시크릿의 원본을 두는 세 가지 길과 etcd를 지나는지 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    rows = [
        (32, "Git\n잠긴 매니페스트", "SOPS\nSealed Secrets", True),
        (18.5, "바깥 비밀 저장소", "External Secrets\nOperator", True),
        (5, "바깥 비밀 저장소", "CSI 드라이버", False),
    ]
    d.text(11, 45.3, "원본이 있는 곳", size=10.5, color=P["dim"])
    d.text(36.5, 45.3, "옮겨 주는 것", size=10.5, color=P["dim"])
    d.text(62.5, 45.3, "클러스터 안 (etcd)", size=10.5, color=P["dim"])
    d.text(89, 45.3, "쓰는 곳", size=10.5, color=P["dim"])
    for y, src, tool, etcd in rows:
        d.box(1.5, y, 19, 9.5, P["brown"])
        d.text(11, y + 4.75, src, size=10.5)
        d.box(28, y, 17, 9.5, P["purple"])
        d.text(36.5, y + 4.75, tool, size=10)
        d.arrow(20.9, y + 4.75, 27.6, y + 4.75)
        d.box(80.5, y, 17, 9.5, P["blue"])
        d.text(89, y + 4.75, "파드", size=11)
        if etcd:
            d.box(54, y, 17, 9.5, P["brown"])
            d.text(62.5, y + 4.75, "시크릿", size=11)
            d.arrow(45.4, y + 4.75, 53.6, y + 4.75)
            d.arrow(71.4, y + 4.75, 80.1, y + 4.75)
        else:
            d.arrow(45.4, y + 4.75, 80.1, y + 4.75)
            d.text(62.5, y + 6.9, "etcd를 거치지 않고 볼륨으로", size=9.5, color=P["dim"])


diagram("47-secret-source", draw, w=11, h=5.2, ymax=48)
