"""CH25 3절 랜섬웨어가 파일을 잠그기까지의 다섯 걸음과 걸음마다 끊는 방법 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 29
W, GAP = 17.4, 2.9
STEPS = [
    ("들어온다", "메일 첨부, 취약점,\n훔친 계정", "패치,\n다중 인증"),
    ("옮겨 다닌다", "공유 폴더,\n옆 PC", "구역 나누기,\n공유 권한 줄이기"),
    ("빼돌린다", "공개하겠다고\n협박할 자료", "나가는 접속\n지켜보기"),
    ("살릴 길을 끊는다", "예전 상태 복사본,\n이어진 백업", "떨어진 곳의\n백업"),
    ("잠그고 협박한다", "암호화한 파일,\n협박 화면", "네트워크 끊기,\n백업에서 복구"),
]


def draw(d):
    P = d.P
    for i, (name, what, cut) in enumerate(STEPS):
        x = 0.8 + i * (W + GAP)
        cx = x + W / 2
        d.box(x, 15.6, W, 12.2, P["brown"])
        d.text(cx, 25.0, name, size=SIZE + 0.8, weight="bold")
        d.text(cx, 19.6, what, size=SIZE - 0.5)
        d.box(x, 1.2, W, 8.0, P["bg"], ec=P["accent"], lw=2.2)
        d.text(cx, 5.2, cut, size=SIZE - 0.2)
        d.arrow(cx, 9.6, cx, 15.2)
        if i < len(STEPS) - 1:
            d.arrow(x + W + 0.2, 21.7, x + W + GAP - 0.2, 21.7, color=P["orange"])


diagram("25-ransomware-steps", draw, w=11.4, h=3.45, ymax=YMAX)
