"""CH25 4절 루트킷이 자리 잡는 층과, 속지 않고 확인하는 방법 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 43
LAYERS = [
    ("명령과 라이브러리", "ps, ls, ifconfig", "사용자 수준 루트킷", "그 명령을 쓴 사람", "깨끗한 곳에서\n가져온 명령으로 본다"),
    ("커널", "파일과 프로세스의 답", "커널 수준 루트킷", "서버의 모든 프로그램", "깨끗한 매체로 부팅해\n디스크를 본다"),
    ("부트로더", "운영체제를 불러온다", "부트킷", "운영체제 전체", "TPM에 적힌 해시를\n깨끗할 때와 견준다"),
]
H, STEP = 9.4, 12.2


def draw(d):
    P = d.P
    for x, name in ((15.5, "서버의 층"), (49, "자리 잡은 것과 속는 쪽"), (84, "확인하는 방법")):
        d.text(x, YMAX - 2.4, name, size=SIZE - 0.5, color=P["dim"])
    for i, (layer, sub, kit, fooled, check) in enumerate(LAYERS):
        y = YMAX - 5.2 - H - i * STEP
        d.box(1, y, 29, H, P["blue"])
        d.text(15.5, y + 6.2, layer, size=SIZE + 0.5, weight="bold")
        d.text(15.5, y + 2.8, sub, size=SIZE - 0.8)
        d.box(35.5, y, 27, H, P["brown"])
        d.text(49, y + 6.2, kit, size=SIZE + 0.5)
        d.text(49, y + 2.8, "속는 쪽: " + fooled, size=SIZE - 0.8)
        d.arrow(35.2, y + H / 2, 30.4, y + H / 2, color=P["orange"])
        d.box(69, y, 30, H, P["bg"], ec=P["accent"], lw=2.2)
        d.text(84, y + H / 2, check, size=SIZE)
        d.arrow(68.6, y + H / 2, 63.0, y + H / 2)
        if i < len(LAYERS) - 1:
            d.arrow(15.5, y - 0.3, 15.5, y - (STEP - H) + 0.3, color=P["edge"], lw=1.4)


diagram("25-rootkit-layers", draw, w=10.6, h=4.6, ymax=YMAX)
