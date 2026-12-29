"""62장 3절: 사람이 차례를 지켜 넣는 것 넷과, 한꺼번에 넣고 저마다 준비되는 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.text(2, 41.5, "차례를 지켜 넣는다", size=10.5, ha="left", color=P["dim"])
    steps = [
        ("게이트웨이 API의\nCRD", "purple"),
        ("Traefik과\n게이트웨이클래스", "green"),
        ("네임스페이스\nfarm", "gray"),
        ("시크릿 둘\nfarm-db, farm-tls", "brown"),
    ]
    x = 2
    for i, (name, color) in enumerate(steps):
        d.box(x, 28, 19, 10, P[color])
        d.text(x + 9.5, 33, name, size=10)
        if i:
            d.arrow(x - 6.2, 33, x - 0.4, 33)
        x += 25.6

    d.path([(88.3, 27.6), (88.3, 22.5), (50, 22.5), (50, 19)])
    d.text(69, 24.2, "kubectl apply -k", size=9.5, color=P["dim"])

    d.box(2, 2, 95.8, 16.6, P["bg"])
    d.text(3.4, 16, "한꺼번에 넣고 저마다 준비된다", size=10.5, ha="left", color=P["dim"])
    x = 4
    for name, color in (("farm-web", "blue"), ("farm-api", "blue"), ("farm-db", "brown"),
                        ("서비스, 라우트", "green"), ("폴리시, PDB, HPA", "gray"), ("field-stats", "blue")):
        d.box(x, 4, 14, 7.6, P[color])
        d.text(x + 7, 7.8, name, size=9.5)
        x += 15.7


diagram("62-order", draw, w=11, h=4.8, ymax=44)
