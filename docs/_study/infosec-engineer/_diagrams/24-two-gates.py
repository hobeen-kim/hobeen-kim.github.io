"""CH24 4절 웹 서버의 요청 넷이 권한 검사와 SELinux의 두 문을 지나는 모습 (light/dark PNG)."""
from _common import diagram

ROWS = [
    ("apache가 웹 문서를", "index.html (644)", 2),
    ("apache가 백업 파일을", "etc-1222.tgz (644)", 1),
    ("apache가 비밀번호 파일을", "shadow (000)", 0),
    ("root가 된 공격자가", "shadow (000)", 1),
]
GATES = [(36, "첫째 문: 파일의 권한 검사\n(임의적 접근통제)"), (62, "둘째 문: SELinux 정책\n(강제적 접근통제)")]
GW, STEP = 12, 9.4


def draw(d):
    P = d.P
    top = 40.5
    for x, name in GATES:
        d.box(x, 1, GW, top - 1, P["purple"], ec=P["accent"], lw=2.0)
        d.text(x + GW / 2, top + 4.4, name, size=11.5)
    for i, (who, what, passed) in enumerate(ROWS):
        y = top - 5.6 - i * STEP
        d.box(1, y - 3.4, 27, 6.8, P["gray"])
        d.text(14.5, y, f"{who}\n{what}", size=11)
        x = 28.4
        for g, (gx, _) in enumerate(GATES):
            if passed > g:
                d.arrow(x, y, gx - 0.4 if g else gx - 0.4, y)
                d.text(gx + GW / 2, y, "허락", size=11.5)
                x = gx + GW + 0.4
            else:
                d.arrow(x, y, gx - 0.4, y, color=P["orange"], ls="--")
                d.text(gx + GW / 2, y, "거부", size=11.5, color=P["orange"])
                break
        ok = passed == 2
        if ok:
            d.arrow(x, y, 85.6, y)
        d.box(86, y - 3.0, 13, 6.0, P["green"] if ok else P["chip"])
        d.text(92.5, y, "열린다" if ok else "막힌다", size=11.5)


diagram("24-two-gates", draw, w=11, h=5.2, ymax=48.5)
