"""CH67 1절 민지의 메일이 소라에게 닿기까지 거치는 곳과 프로토콜 (light/dark PNG)."""
from _common import diagram

TOP, BOT, H = 25.5, 3.0, 11.0
W = 24


def draw(d):
    P = d.P

    def node(x, y, name, role, color):
        d.box(x, y, W, H, P[color])
        d.text(x + W / 2, y + 7.4, name, size=11)
        d.text(x + W / 2, y + 3.4, role, size=10.5)

    # 윗줄: 민지 쪽에서 새싹농장의 메일 서버까지
    node(1, TOP, "민지의 메일 프로그램", "MUA", "gray")
    node(38, TOP, "smtp.customer.example", "MSA, MTA", "blue")
    node(75, TOP, "mail.saessak.example", "MTA, MDA", "blue")
    d.arrow(25.3, TOP + H / 2, 37.7, TOP + H / 2)
    d.text(31.5, TOP + H / 2 + 3.6, "SMTP\n465, 587", size=10)
    d.arrow(62.3, TOP + H / 2, 74.7, TOP + H / 2)
    d.text(68.5, TOP + H / 2 + 3.6, "SMTP\n25", size=10)
    # MX 레코드를 묻는다
    d.box(41, 41.4, 18, 5.2, P["purple"])
    d.text(50, 44, "DNS", size=11)
    d.arrow(50, TOP + H + 0.3, 50, 41.1, style="<|-|>", lw=1.5)
    d.text(51.6, 38.9, "saessak.example의 MX", size=10, ha="left")
    # 아랫줄: 편지함과 소라
    node(75, BOT, "소라의 편지함", "서버 안의 저장소", "green")
    node(38, BOT, "소라의 메일 프로그램", "MUA", "gray")
    d.arrow(87, TOP - 0.3, 87, BOT + H + 0.3)
    d.text(88.6, 19.7, "MDA가 넣는다", size=10, ha="left")
    d.arrow(74.7, BOT + H / 2, 62.3, BOT + H / 2)
    d.text(68.5, BOT + H / 2 + 4.6, "IMAP 993\nPOP3 995", size=10)


diagram("67-mail-path", draw, w=11, h=5.0, ymax=47.5)
