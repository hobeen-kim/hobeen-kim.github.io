"""CH20 4절 사람, 역할, 권한: 준호가 자리를 옮기면 선 하나만 바뀐다 (light/dark PNG)."""
from _common import diagram

SIZE = 11.5
YMAX = 49
H = 6.4
PEOPLE = {"소라": 32.0, "준호": 18.6, "민지": 5.2}
ROLES = {"운영 담당": 36.0, "배송 담당": 25.2, "창고 담당": 14.4, "고객": 3.6}
RIGHTS = {"서버 설정 쓰기": 36.0, "배송 상태 쓰기": 27.9, "주문 읽기": 19.8, "재고 쓰기": 11.7, "가격표 읽기": 3.6}
P_X, P_W = 2.0, 17.0
R_X, R_W = 40.0, 20.0
G_X, G_W = 77.0, 21.5


def draw(d):
    P, ax = d.P, d.ax

    def column(x, w, title):
        d.text(x + w / 2, 46.2, title, size=SIZE + 0.5, color=P["dim"], weight="bold")

    column(P_X, P_W, "사용자")
    column(R_X, R_W, "역할")
    column(G_X, G_W, "권한")
    for name, y in PEOPLE.items():
        d.box(P_X, y, P_W, H, P["gray"])
        d.text(P_X + P_W / 2, y + H / 2, name, size=SIZE)
    for name, y in ROLES.items():
        d.box(R_X, y, R_W, H, P["purple"])
        d.text(R_X + R_W / 2, y + H / 2, name, size=SIZE)
    for name, y in RIGHTS.items():
        d.box(G_X, y, G_W, H, P["chip"])
        d.text(G_X + G_W / 2, y + H / 2, name, size=SIZE)

    def assign(who, role, **kw):
        d.arrow(P_X + P_W + 0.3, PEOPLE[who] + H / 2, R_X - 0.3, ROLES[role] + H / 2, **kw)

    def grant(role, right):
        ax.plot([R_X + R_W + 0.3, G_X - 0.3], [ROLES[role] + H / 2, RIGHTS[right] + H / 2],
                color=P["edge"], lw=1.6, zorder=1)

    for who, role in (("소라", "운영 담당"), ("소라", "배송 담당"), ("민지", "고객")):
        assign(who, role, color=P["dim"], lw=1.5)
    assign("준호", "배송 담당", color=P["orange"], ls="--")
    assign("준호", "창고 담당", lw=2.4)
    d.text(29.0, 27.4, "뺀다", size=SIZE - 1, color=P["orange"])
    d.text(28.5, 16.0, "새로 넣는다", size=SIZE - 1, color=P["accent"])

    for role, rights in {"운영 담당": ["서버 설정 쓰기"], "배송 담당": ["배송 상태 쓰기", "주문 읽기"],
                         "창고 담당": ["주문 읽기", "재고 쓰기"], "고객": ["가격표 읽기"]}.items():
        for right in rights:
            grant(role, right)


diagram("20-rbac-roles", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
