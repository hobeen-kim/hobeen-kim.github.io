"""CH54 1절 정보 수집의 세 단계와 단계마다 남는 흔적 (light/dark PNG)."""
from _common import diagram

SIZE = 11
STEPS = [
    ("풋프린팅", "공개된 것만 모은다", "담당자, 쓰는 프로그램\n도메인과 주소", "거의 없다", None),
    ("스캐닝", "문을 두드린다", "켜진 호스트\n열린 포트", "방화벽과\n침입탐지시스템", "accent"),
    ("목록화", "열린 문에 묻는다", "프로그램의 판\n계정, 공유 폴더", "서비스의 로그", "accent"),
]


def draw(d):
    P = d.P
    w, gap, left = 25.5, 5.5, 11.5
    d.text(5, 30.0, "하는 일", size=SIZE - 0.5, color=P["dim"])
    d.text(5, 20.2, "얻는 것", size=SIZE - 0.5, color=P["dim"])
    d.text(5, 6.4, "남는 곳", size=SIZE - 0.5, color=P["dim"])
    for i, (name, what, gain, trace, mark) in enumerate(STEPS):
        x = left + i * (w + gap)
        cx = x + w / 2
        d.box(x, 15.0, w, 22.0, P["brown"])
        d.text(cx, 34.2, name, size=SIZE + 1.5, weight="bold")
        d.text(cx, 30.0, what, size=SIZE)
        d.ax.plot([x + 2, x + w - 2], [26.4, 26.4], color=P["edge"], lw=1.0, zorder=3)
        d.text(cx, 20.2, gain, size=SIZE)
        d.box(x, 2.4, w, 8.0, P["blue"] if mark else P["chip"], ec=P[mark] if mark else None, lw=2.0 if mark else 1.2)
        d.text(cx, 6.4, trace, size=SIZE)
        d.arrow(cx, 14.6, cx, 10.9, color=P["orange" if mark else "edge"], lw=1.6)
        if i < 2:
            d.arrow(x + w + 0.5, 26.4, x + w + gap - 0.5, 26.4, color=P["orange"])


diagram("54-recon-steps", draw, w=10.2, h=4.0, ymax=39)
