"""CH12 4절 열쇠 하나를 나눠 가질 때와 열쇠 한 쌍을 쓸 때 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def panel(x, title, server_key, api_key, leak, color):
        d.box(x, 3.0, 47.4, 43.0, P["chip"])
        cx = x + 23.7
        d.text(cx, 42.8, title, size=12)
        d.box(cx - 11, 29.2, 22, 10.4, P["purple"])
        d.text(cx, 37.0, "인가 서버", size=10.5)
        d.box(cx - 8, 30.6, 16, 4.2, P["bg"], ec=P["orange"], lw=1.4)
        d.text(cx, 32.7, server_key, size=10)
        for i, name in enumerate(("작업 기록 API", "알림 API", "밭 통계 API")):
            ax = x + 8.6 + i * 15.1
            d.arrow(cx + (i - 1) * 6, 28.8, ax, 24.4, color=P["edge"], lw=1.4)
            d.box(ax - 6.9, 13.4, 13.8, 10.6, P["green"], ec=color if i == 2 else None, lw=2.2 if i == 2 else 1.4)
            d.text(ax, 21.2, name, size=10)
            secret = api_key == server_key
            d.box(ax - 5.7, 14.8, 11.4, 4.2, P["bg"], ec=P["orange"] if secret else P["accent"], lw=1.4)
            d.text(ax, 16.9, api_key, size=9.8)
        d.arrow(x + 38.8, 13.0, x + 38.8, 9.6, color=color)
        d.text(x + 45.6, 6.2, leak, size=10.5, ha="right")

    panel(1.4, "열쇠 하나 (HS256)", "비밀 키", "비밀 키", "여기서 새면 토큰을 만들 수 있다", P["orange"])
    panel(51.2, "열쇠 한 쌍 (RS256)", "개인 키", "공개 키", "여기서 새도 확인만 할 수 있다", P["accent"])


diagram("12-key-sharing", draw, w=11, h=5.1, ymax=47.4)
