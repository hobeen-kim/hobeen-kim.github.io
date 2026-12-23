"""CH4 4절 같은 보안 강도를 내는 키의 길이: NIST SP 800-57 1부 개정 5판의 표 2 (light/dark PNG)."""
from _common import diagram

# (보안 강도, [(알고리즘, 키의 비트 수)])
GROUPS = [
    (112, [("3DES", 168), ("타원곡선", 224), ("RSA, 디피-헬먼", 2048)]),
    (128, [("AES", 128), ("타원곡선", 256), ("RSA, 디피-헬먼", 3072)]),
    (192, [("AES", 192), ("타원곡선", 384), ("RSA, 디피-헬먼", 7680)]),
    (256, [("AES", 256), ("타원곡선", 512), ("RSA, 디피-헬먼", 15360)]),
]
W, YMAX = 10, 50.4
X0, SPAN = 31, 60                 # 막대가 시작하는 자리와, 가장 긴 막대의 길이
BAR, STEP, GROUP = 1.9, 3.1, 11.8
LONGEST = max(bits for _, rows in GROUPS for _, bits in rows)


def draw(d):
    P, ax = d.P, d.ax
    d.text(1, 48.2, "보안 강도", size=10, color=P["dim"], ha="left")
    d.text(X0, 48.2, "키의 길이(비트)", size=10, color=P["dim"], ha="left")
    for g, (strength, rows) in enumerate(GROUPS):
        top = 44.4 - g * GROUP
        if g:
            ax.plot([1, 99], [top + 2.8] * 2, color=P["edge"], lw=0.8, alpha=0.5, zorder=0)
        d.text(1, top - STEP, f"{strength}비트", size=13, ha="left", weight="bold")
        for i, (name, bits) in enumerate(rows):
            y, hot = top - i * STEP, name.startswith("RSA")
            d.text(X0 - 1.2, y, name, size=10, ha="right")
            ax.barh(y, SPAN * bits / LONGEST, height=BAR, left=X0, color=P["accent" if hot else "edge"], zorder=2)
            d.text(X0 + SPAN * bits / LONGEST + 0.9, y, f"{bits:,}", size=10, ha="left")
    ax.plot([X0, X0], [44.4 + 1.6, 44.4 - 3 * GROUP - 2 * STEP - 1.6], color=P["edge"], lw=1.0, zorder=3)


diagram("04-key-length", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
