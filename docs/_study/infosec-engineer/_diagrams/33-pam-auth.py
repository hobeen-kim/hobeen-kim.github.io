"""CH33 4절 auth 여섯 줄을 세 사람이 지나가는 모습 (light/dark PNG)."""
from _common import diagram

LINES = [
    ("required", "pam_env.so"),
    ("required", "pam_faillock.so preauth"),
    ("sufficient", "pam_unix.so"),
    ("required", "pam_faillock.so authfail"),
    ("required", "pam_deny.so"),
]
LANES = [
    ("맞는 비밀번호", ["통과", "통과", "성공, 여기서 끝"], True),
    ("틀린 비밀번호", ["통과", "통과", "실패, 넘어감", "실패를 적는다", "거절"], False),
    ("잠긴 계정에\n맞는 비밀번호", ["통과", "실패, 계속 감", "맞아도 못 끝남", "실패", "거절"], False),
]


def draw(d):
    P = d.P
    top, step, h = 35.2, 8.4, 6
    for i, (control, module) in enumerate(LINES):
        y = top - i * step
        d.box(1, y, 36, h, P["purple"])
        d.text(9, y + h / 2, control, size=11.5)
        d.text(25, y + h / 2, module, size=11.5)
    for n, (title, marks, ok) in enumerate(LANES):
        x, w = 41 + n * 20, 18
        d.text(x + w / 2, 45.4, title, size=11.5)
        for i, mark in enumerate(marks):
            y = top - i * step
            last = i == len(marks) - 1
            ec = (P["accent"] if ok else P["orange"]) if last else None
            d.box(x, y, w, h, P["blue"] if ok and last else P["chip"], ec=ec, lw=2.4 if last else 1.2)
            d.text(x + w / 2, y + h / 2, mark, size=11)
            if not last:
                d.arrow(x + w / 2, y - 0.2, x + w / 2, y - step + h + 0.2, lw=1.4)


diagram("33-pam-auth", draw, w=11.5, h=5.2, ymax=49)
