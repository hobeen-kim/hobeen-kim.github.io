"""CH07 5절 필수 작업이 끼어드는 자리와 거는 네 가지 길 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    y = 5
    flow = [(8, 22, "아이디와 비밀번호를\n확인한다", "purple"),
            (39, 22, "필수 작업\n(새 비밀번호, 메일 확인 …)", "purple"),
            (70, 22, "앱으로 돌아간다", "blue")]
    for x, w, t, c in flow:
        d.box(x, y, w, 10, P[c])
        d.text(x + w / 2, y + 5, t, size=10.4)
    d.arrow(30.5, y + 5, 38.4, y + 5)
    d.arrow(61.5, y + 5, 69.4, y + 5)
    ways = [(2, "관리자가 사용자에게\n달아 둔다"), (27, "새 사용자에게\n기본으로 단다"),
            (52, "앱이 부른다\n(kc_action)"), (77, "Keycloak이 스스로\n(프로필이 비었을 때)")]
    for x, t in ways:
        d.box(x, 27, 21, 8.6, P["chip"])
        d.text(x + 10.5, 31.3, t, size=10)
        cx = x + 10.5
        tx = 50 + (cx - 50) * 0.22
        d.arrow(cx, 26.6, tx, y + 10.6, color=P["edge"], lw=1.4)


diagram("07-required-actions", draw, w=10.5, h=3.8, ymax=38)
