"""CH11 2절 요구 한 문장이 자원, 스코프, 정책, 권한으로 나뉘는 모습 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P, ax = d.P, d.ax
    # 요구 문장. 낱말마다 아래의 부품으로 이어진다
    words = [(22, "준호는"), (50, "3번 밭을"), (78, "고칠 수 있다")]
    for x, s in words:
        d.text(x, 43.0, s, size=14)
        ax.plot([x - 8.5, x + 8.5], [40.6, 40.6], color=P["accent"], lw=1.6)

    parts = [
        (22, "정책", "준호인가", "gray"),
        (50, "자원", "field-3", "green"),
        (78, "스코프", "view, edit", "green"),
    ]
    for x, name, value, color in parts:
        d.arrow(x, 39.8, x, 33.4, color=P["edge"], lw=1.4)
        d.box(x - 10, 23.2, 20, 9.6, P[color])
        d.text(x, 29.9, name, size=11.5)
        d.text(x, 26.0, value, size=10, color=P["dim"])
        d.arrow(x, 22.6, x, 16.0, color=P["accent"], lw=1.6)

    d.box(12, 5.6, 76, 9.8, P["purple"])
    d.text(50, 12.2, "권한: 3번 밭 고치기", size=11.5)
    d.text(50, 8.4, "이 자원의 이 동작은 이 정책을 통과해야 한다", size=10)


diagram("11-four-parts", draw, w=9.5, h=4.6, ymax=47)
