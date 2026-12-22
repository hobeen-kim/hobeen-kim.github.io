"""CH28 4절 민지가 시킨 일이 두 서버를 지날 때 토큰마다 적힌 이름 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    y = 33.5
    for x, w, label, color in ((1.5, 11, "민지", "gray"), (27, 13, "AI 비서", "blue"),
                               (55.5, 14, "MCP 서버", "green"), (84.5, 14, "새싹농장\nAPI", "green")):
        d.box(x, y, w, 9, P[color])
        d.text(x + w / 2, y + 4.5, label, size=11)
    d.arrow(13.2, y + 4.5, 26.4, y + 4.5)
    d.text(19.8, y + 7.6, "일정을 짜 줘", size=9.4, color=P["dim"])
    d.arrow(40.7, y + 4.5, 54.9, y + 4.5)
    d.arrow(70.2, y + 4.5, 83.9, y + 4.5)

    def card(cx, title, rows):
        d.box(cx - 12.5, 12.6, 25, 17.4, P["chip"])
        d.text(cx, 27.2, title, size=10)
        for i, (key, value, color) in enumerate(rows):
            yy = 22.8 - i * 4
            d.text(cx - 10.6, yy, key, size=9.6, color=P["dim"], ha="left")
            d.text(cx - 3.4, yy, value, size=9.6, color=P[color], ha="left")

    card(47.8, "AI 비서가 받은 토큰", (("sub", "민지", "text"), ("azp", "AI 비서", "text"), ("aud", "MCP 서버", "text")))
    card(77, "바꿔 받은 토큰", (("sub", "민지", "text"), ("azp", "MCP 서버", "orange"), ("aud", "새싹농장 API", "text")))
    d.arrow(47.8, 37.2, 47.8, 30.4, color=P["edge"], style="-", lw=1.0, ls=":")
    d.arrow(77, 37.2, 77, 30.4, color=P["edge"], style="-", lw=1.0, ls=":")

    d.box(64.5, 1.5, 25, 8.6, P["bg"], ec=P["violet"])
    d.text(66.4, 7.6, "act", size=9.6, color=P["dim"], ha="left")
    d.text(73.6, 7.6, "MCP 서버", size=9.6, ha="left")
    d.text(73.6, 3.8, "그 앞은 AI 비서", size=9.6, ha="left")
    d.text(62.6, 5.8, "규격이 마련한 칸", size=9.4, color=P["violet"], ha="right")


diagram("28-token-chain", draw, w=10.5, h=4.6, ymax=44.5)
