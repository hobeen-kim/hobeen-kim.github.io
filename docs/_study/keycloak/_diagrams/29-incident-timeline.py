"""CH29 2절 소라의 계정으로 벌어진 일이 어느 기록에 남았는지 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    lanes = [(31, "사용자 이벤트"), (17.5, "관리 이벤트"), (4, "기록 없음")]
    for y, name in lanes:
        d.box(1.5, y, 97, 11, P["bg"])
        d.text(9.5, y + 5.5, name, size=10.4)
        d.ax.plot([17.5, 17.5], [y + 1, y + 10], color=P["edge"], lw=1.0)
    steps = [
        (0, "10:53:26", "비밀번호를\n세 번 틀림", "blue"),
        (0, "10:53:31", "새싹농장 웹\n로그인", "blue"),
        (0, "10:53:33", "관리 콘솔\n로그인", "blue"),
        (2, None, "준호의 정보를\n열어 봄", "gray"),
        (1, "10:53:35", "준호에게\noperator 역할", "purple"),
        (1, "10:53:36", "준호의\n이메일 변경", "purple"),
        (1, "10:53:37", "준호의 비밀번호\n재설정", "purple"),
    ]
    w, x0, gap = 10.4, 18.6, 0.85
    prev = None
    for i, (lane, when, what, color) in enumerate(steps):
        x, y = x0 + i * (w + gap), lanes[lane][0]
        d.box(x, y + 1.6, w, 7.8, P[color], ec=P["orange"] if lane == 2 else None, lw=1.8 if lane == 2 else 1.4)
        d.text(x + w / 2, y + 5.5, what, size=8.8)
        if when:
            d.text(x + w / 2, 44.6, when, size=8.8, color=P["dim"])
    d.text(9.5, 44.6, "시각", size=9.4, color=P["dim"])


diagram("29-incident-timeline", draw, w=11.5, h=4.7, ymax=47)
