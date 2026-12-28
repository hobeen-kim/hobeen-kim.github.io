"""59장 4절: 계정마다 테이블에서 할 수 있는 일. 전에는 모두 root였다 (light/dark PNG)."""
from _common import cell, diagram

HEAD = ["member", "orders", "order_item", "product", "staff", "구조 바꾸기"]
ROWS = [
    ("shop_app", "주문을 받는 앱", ["읽기 넣기 고치기", "읽기 넣기 고치기", "읽기 넣기", "읽기 고치기", "", ""]),
    ("shop_batch", "밤의 매출 집계", ["", "읽기", "읽기", "", "", ""]),
    ("delivery_team", "배송하는 사람들", ["읽기(세 칸)", "읽기, 상태 고치기", "읽기", "읽기(두 칸)", "", ""]),
    ("sora", "소라의 평소", ["읽기", "읽기", "읽기", "읽기", "읽기", ""]),
    ("shop_deploy", "배포 도구", ["전부", "전부", "전부", "전부", "전부", "바꾸기"]),
]
W0, W = 21, 12.8


def draw(d):
    P = d.P
    H = 3.5

    def row(y, name, who, vals, fill):
        d.text(1, y + H / 2 + 0.95, name, size=9.5, ha="left")
        d.text(1, y + H / 2 - 0.95, who, size=8, ha="left", color=P["dim"])
        for i, v in enumerate(vals):
            cell(d, W0 + i * W, y, W, v or "-", P[fill] if v else P["bg"], color=None if v else P["dim"], size=8.6)

    top = 26.0
    for i, h in enumerate(HEAD):
        cell(d, W0 + i * W, top, W, h, P["gray"], size=9.5)
    row(top - H, "root", "전에는 모두가", ["전부"] * 6, "purple")
    y = top - H - 1.6
    for name, who, vals in ROWS:
        y -= H + 0.5
        row(y, name, who, vals, "blue")


diagram("59-who-reaches", draw, w=10, h=3.0, xmax=100, ymax=30)
