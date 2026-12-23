"""CH63 3절 견적서 사건의 자리 여섯을 백신, EDR, XDR, SIEM이 어디까지 보는지 놓은 그림 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 46
X0, W, GAP = 8.6, 14.3, 0.9
PLACES = [
    ("메일 서버", "사칭 메일이\n도착", "blue"),
    ("PC의 파일", "견적서와\nupdater.exe", "gray"),
    ("PC의 행동", "파워셸 실행,\n예약 작업", "gray"),
    ("방화벽", "한 시간마다\n바깥에 접속", "chip"),
    ("파일 서버, 계정", "하루 몇 분씩\n폴더 뒤지기", "blue"),
    ("그 밖의 서버", None, "blue"),
]
TOOLS = [
    ("백신", 1, 1, "아는 파일인가", True),
    ("EDR", 1, 2, "PC에서 무엇이 무엇을 했나", True),
    ("XDR", 0, 4, "이어 놓은 여러 곳을 한 사건으로", True),
    ("SIEM", 0, 5, "로그를 보내오는 곳이면 어디든, 우리가 만든 규칙으로", False),
]


def left(i):
    return X0 + i * (W + GAP)


def draw(d):
    P, ax = d.P, d.ax
    for i, (place, scene, color) in enumerate(PLACES):
        x, cx = left(i), left(i) + W / 2
        d.box(x, 39.4, W, 5.6, P[color], ec=P["accent"] if place == "방화벽" else None,
              lw=2.0 if place == "방화벽" else 1.4)
        d.text(cx, 42.2, place, size=SIZE, weight="bold")
        if scene:
            d.box(x, 29.8, W, 7.6, P["brown"])
            d.text(cx, 33.6, scene, size=SIZE)
        else:
            d.text(cx, 33.6, "이번에는\n일이 없었다", size=SIZE, color=P["dim"])
        ax.plot([cx, cx], [1.6, 29.4], color=P["edge"], lw=0.9, ls=(0, (3, 4)), zorder=1)

    y = 22.4
    for name, a, b, label, solid in TOOLS:
        x1, x2 = left(a), left(b) + W
        d.text(X0 - 1.6, y + 2.6, name, size=SIZE + 0.5, weight="bold", ha="right")
        d.box(x1, y, x2 - x1, 5.2, P["bg"], ec=P["accent"] if solid else P["violet"], lw=2.2)
        d.text((x1 + x2) / 2, y + 2.6, label, size=SIZE)
        y -= 7.0


diagram("63-who-sees-what", draw, w=11.6, h=YMAX * 0.112, ymax=YMAX)
