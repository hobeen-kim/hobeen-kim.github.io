"""6장 4절: 민지네 농장의 이메일이 바뀔 때 고쳐야 하는 칸. 이메일이 기본 키면 다섯, 번호가 기본 키면 하나다 (light/dark PNG)."""
from _common import ROW_H, diagram, table

MAIL = "minji@customer.example"
ORDERS = ("20406", "20410", "20414", "20418")
TOP, LOW = 32.2, 19.4


def draw(d):
    P = d.P
    # 왼쪽: 이메일이 기본 키
    d.text(1, 38.4, "이메일이 기본 키일 때", size=11, ha="left")
    d.text(45, 38.4, "고칠 칸 5", size=11, color=P["orange"], ha="right")
    table(d, 1, TOP, "member", ("email", "name"), [(MAIL, "민지네 농장")], (22, 14), marks={(0, 0): "brown"})
    table(d, 1, LOW, "orders", ("id", "member_email"), [(o, MAIL) for o in ORDERS], (9, 22),
          marks={(i, 1): "brown" for i in range(4)})
    d.arrow(23, LOW + 0.3, 14, TOP - 2 * ROW_H - 0.4, lw=1.8)

    # 오른쪽: 번호가 기본 키
    d.text(56, 38.4, "번호가 기본 키일 때", size=11, ha="left")
    d.text(99, 38.4, "고칠 칸 1", size=11, color=P["orange"], ha="right")
    table(d, 56, TOP, "member", ("id", "name", "email"), [("1042", "민지네 농장", MAIL)], (8, 13, 22),
          marks={(0, 2): "brown"})
    table(d, 56, LOW, "orders", ("id", "member_id"), [(o, "1042") for o in ORDERS], (9, 12))
    d.arrow(71, LOW + 0.3, 61, TOP - 2 * ROW_H - 0.4, lw=1.8)


diagram("06-email-key", draw, w=10, h=4.05, xmax=100, ymax=40.5)
