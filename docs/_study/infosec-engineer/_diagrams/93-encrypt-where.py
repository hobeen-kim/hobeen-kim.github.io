"""CH93 3절 개인정보가 놓인 자리와 오가는 길마다 암호화해야 하는 것 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 60
ROW = 5.4
# (누구의 것, [(무엇, 저장하는 법, 의무인가)])
DB = [
    ("회원", [("비밀번호", "일방향 암호화", True),
             ("환불 계좌번호", "암호화", True),
             ("이름, 전화번호", "의무 없음", False)]),
    ("직원", [("주민등록번호", "암호화", True),
             ("운전면허번호", "위험도 분석에 따라", None)]),
]


def draw(d):
    P = d.P

    def zone(x, y, w, h, name):
        d.box(x, y, w, h, P["chip"])
        d.text(x + w / 2, y + h - 2.6, name, size=SIZE + 1, weight="bold")

    def tag(x, y, w, s, must):
        ec = {True: P["accent"], False: P["edge"], None: P["orange"]}[must]
        d.box(x, y, w, 4.0, P["bg"], ec=ec, lw=1.8 if must is not False else 1.0, r=0.02)
        d.text(x + w / 2, y + 2.0, s, size=SIZE - 0.5, color=P["dim"] if must is False else None)

    zone(1, 40, 20, 19, "인터넷")
    d.box(3, 42.4, 16, 9.6, P["gray"])
    d.text(11, 47.2, "민지의\n브라우저", size=SIZE)

    zone(1, 1, 20, 23, "사무실")
    d.box(2.6, 3, 16.8, 15.0, P["gray"])
    d.text(11, 15.2, "소라의 PC", size=SIZE)
    d.text(11, 11.4, "내려받은 명단", size=SIZE - 0.5)
    tag(4.0, 4.8, 14, "파일째 암호화", True)

    zone(38.5, 40, 14, 19, "DMZ")
    d.box(40.5, 42.4, 10, 9.6, P["blue"])
    d.text(45.5, 47.2, "web", size=SIZE + 1, weight="bold")

    zone(62, 1, 37, 58, "내부 서버망")
    d.box(63.8, 3, 33.4, 49.0, P["green"])
    d.text(80.5, 49.0, "db", size=SIZE + 1, weight="bold")
    y = 47.0
    for who, rows in DB:
        y -= 3.0
        d.text(65.6, y, who, size=SIZE, weight="bold", ha="left")
        y -= 1.0
        for what, how, must in rows:
            y -= ROW
            d.text(66.6, y + 2.0, what, size=SIZE - 0.5, ha="left")
            tag(78.8, y, 17.2, how, must)
        y -= 3.4

    d.arrow(19.6, 47.2, 39.9, 47.2, lw=2.2, style="<|-|>")
    d.text(29.8, 51.2, "모든 개인정보를\n암호화해 보낸다", size=SIZE)
    d.arrow(51.1, 47.2, 63.2, 47.2, lw=2.2, style="<|-|>")
    d.ax.plot([57.2, 57.2], [36.6, 46.2], color=P["edge"], lw=1, ls=(0, (3, 3)), zorder=1)
    d.text(53.6, 33.8, "비밀번호는 안에서\n오갈 때도 암호화", size=SIZE)
    d.path([(63.4, 10.5), (20.2, 10.5)], color=P["dim"], lw=1.6)
    d.text(41.5, 13.2, "내려받기", size=SIZE)


diagram("93-encrypt-where", draw, w=9.8, h=YMAX * 0.1, ymax=YMAX)
