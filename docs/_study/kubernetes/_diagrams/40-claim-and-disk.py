"""40장 1절: 앱은 신청서(PVC)만 가리키고, 신청서가 디스크(PV)와 짝을 짓는다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(2, 3, 48, 29, P["chip"])
    d.text(26, 28.8, "네임스페이스 farm: 앱을 만드는 사람", size=10.5, color=P["dim"])
    d.box(5, 9, 18, 12, P["blue"])
    d.text(14, 15, "파드\nfarm-photo", size=10.5)
    d.box(31, 9, 16, 12, P["brown"], ec=P["accent"], lw=2.2)
    d.text(39, 15, "PVC photos\n1Gi, RWO", size=10.5)
    d.arrow(23.6, 15, 30.4, 15)
    d.text(27, 6, "claimName: photos", size=9.5)

    d.box(58, 3, 40, 29, P["gray"])
    d.text(78, 28.8, "클러스터 전체: 저장소를 돌보는 쪽", size=10.5, color=P["dim"])
    d.box(61, 9, 15, 12, P["brown"], ec=P["accent"], lw=2.2)
    d.text(68.5, 15, "PV\npvc-59b5…", size=10.5)
    d.box(82, 9, 13, 12, P["brown"])
    d.text(88.5, 15, "실제 디스크", size=10.5)
    d.arrow(47.6, 15, 60.4, 15, style="<|-|>")
    d.text(54, 17.4, "Bound", size=10.5, color=P["accent"])
    d.arrow(76.6, 15, 81.4, 15)


diagram("40-claim-and-disk", draw, w=11, h=3.8, ymax=34)
