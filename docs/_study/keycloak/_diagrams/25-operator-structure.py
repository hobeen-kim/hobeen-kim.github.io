"""CH25 1절 우리가 적는 리소스와 Operator가 만드는 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    # 왼쪽: 우리가 적는 것
    d.box(1.5, 13, 25, 37.5, P["chip"])
    d.text(14, 47.2, "우리가 적는 것", size=11)
    for y, label in ((35.2, "Keycloak\n리소스"), (25.4, "KeycloakRealmImport\n리소스"), (15.6, "Secret\n(DB 비밀번호)")):
        d.box(4, y, 20, 8, P["gray"])
        d.text(14, y + 4, label, size=10.2)

    # 가운데: Operator
    d.box(35.5, 28.5, 15.5, 13, P["purple"], ec=P["accent"], lw=1.8)
    d.text(43.25, 35, "Keycloak\nOperator", size=11.4)
    d.arrow(27.2, 39.2, 35, 37.4)
    d.arrow(27.2, 29.4, 35, 32.2)
    d.text(31, 41.2, "읽는다", size=9.6, color=P["dim"])

    # 오른쪽: Operator가 만드는 것
    d.box(60, 13, 38.5, 37.5, P["chip"])
    d.text(79.25, 47.2, "Operator가 만드는 것", size=11)
    d.arrow(51.6, 35, 59.4, 35)
    d.text(55.5, 37.6, "만들고\n맞춘다", size=9.6, color=P["dim"], va="bottom")
    d.box(62.5, 30.4, 33.5, 13.6, P["bg"])
    d.text(65, 41.4, "StatefulSet", size=10, ha="left", color=P["dim"])
    for x, name in ((64.6, "Pod\nsaessak-kc-0"), (80, "Pod\nsaessak-kc-1")):
        d.box(x, 31.8, 14, 7.6, P["purple"])
        d.text(x + 7, 35.6, name, size=9.6)
    cells = ["Service", "NetworkPolicy", "Ingress", "Secret\n(첫 관리자)", "Job\n(Realm 넣기)"]
    pos = ((62.5, 22.8, 16), (80, 22.8, 16), (62.5, 14.8, 10), (74, 14.8, 10.4), (85.6, 14.8, 10.4))
    for (x, y, w), name in zip(pos, cells):
        d.box(x, y, w, 6.4, P["gray"])
        d.text(x + w / 2, y + 3.2, name, size=9.4)

    # 아래: 직접 준비하는 DB
    d.box(62.5, 1.2, 33.5, 6.6, P["chip"], ec=P["orange"])
    d.text(79.25, 4.5, "데이터베이스 (직접 준비한다)", size=10.4)
    d.arrow(79.25, 12.6, 79.25, 8.2, color=P["edge"], lw=1.5)


diagram("25-operator-structure", draw, w=11, h=5.8, ymax=52)
