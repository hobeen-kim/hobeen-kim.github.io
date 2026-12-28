"""61장 5절: 조건이 없는 같은 쿼리인데 행 단위 접근 제어가 요청한 회원의 행만 내준다 (light/dark PNG)."""
from _common import ROW_H, diagram, table

ROWS = [("20414", "1042", "done"), ("20415", "1043", "done"), ("20416", "1046", "done"),
        ("20417", "1044", "shipping"), ("20418", "1042", "paid")]


def draw(d):
    P = d.P
    top = 23.2
    ys = table(d, 35, top, "orders의 뒤쪽 다섯 행", ("id", "member_id", "status"), ROWS, (9, 11.5, 10.5),
               dim=(1, 2), marks={(3, 0): "purple", (3, 1): "purple", (3, 2): "purple"})

    def side(x, who, num, rows, fill, src, color):
        d.box(x, 15.4, 27, 7.8, P["gray"])
        d.text(x + 13.5, 21.4, who, size=10.5)
        d.text(x + 13.5, 19.1, f"app.member_id = {num}", size=9.5, color=P["dim"])
        d.text(x + 13.5, 16.9, "SELECT id, status FROM orders", size=9.5)
        got = table(d, x + 3.5, 11.6, "돌아온 행", ("id", "status"), rows, (9.5, 10.5), fill=fill)
        for i, r in enumerate(src):
            if x < 35:
                d.arrow(34.7, ys[r], x + 3.5 + 20.3, got[i], color=color)
            else:
                d.arrow(66.3, ys[r], x + 3.5 - 0.3, got[i], color=color)

    side(1, "민지네 농장의 요청", 1042, [("20414", "done"), ("20418", "paid")], "blue", (0, 4), P["accent"])
    side(72, "햇살농협의 요청", 1044, [("20417", "shipping")], "purple", (3,), P["violet"])


diagram("61-own-rows", draw, w=10, h=2.62, xmax=100, ymax=26.2)
