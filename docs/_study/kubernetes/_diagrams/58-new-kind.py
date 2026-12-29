"""58장 1절: CRD를 넣으면 API 서버에 새 종류의 주소가 열린다. 지켜보는 컨트롤러는 아직 없다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 왼쪽: 보내는 것
    d.box(1, 27, 19, 10, P["gray"])
    d.text(10.5, 32, "디플로이먼트\nfarm-api", size=10.2)
    d.box(1, 8, 19, 10, P["gray"])
    d.text(10.5, 13, "FieldReport\nfront", size=10.2)

    # 가운데: API 서버
    d.box(31, 3, 30, 46, P["chip"])
    d.text(46, 46, "API 서버", size=11)
    d.box(33.5, 27, 25, 10, P["purple"])
    d.text(46, 32, "/apis/apps/v1/\n…/deployments", size=10)
    d.box(33.5, 8, 25, 10, P["purple"], ec=P["accent"], lw=2.4)
    d.text(46, 13, "/apis/saessak.example/v1/\n…/fieldreports", size=10)
    d.arrow(20.6, 32, 33, 32)
    d.arrow(20.6, 13, 33, 13)

    # CRD가 문을 연다
    d.text(46, 22.6, "CRD가 연 주소", size=9.5, color=P["dim"])

    # 저장
    d.box(70, 17.5, 9, 10, P["brown"])
    d.text(74.5, 22.5, "etcd", size=10.5)
    d.arrow(59, 29.4, 69.6, 25)
    d.arrow(59, 15.6, 69.6, 20)

    # 지켜보는 쪽
    d.box(83, 28.5, 16, 10, P["purple"])
    d.text(91, 33.5, "디플로이먼트\n컨트롤러", size=10)
    d.arrow(82.6, 34.5, 59, 34.5, ls="--")
    d.text(72, 36.8, "지켜본다", size=9.5, color=P["dim"])
    d.box(83, 6.5, 16, 10, P["bg"], ec=P["orange"], lw=2)
    d.text(91, 11.5, "아무도 없다", size=10, color=P["orange"])
    d.arrow(82.6, 10.5, 59, 10.5, color=P["orange"], ls="--")


diagram("58-new-kind", draw, w=11.5, h=5, ymax=51)
