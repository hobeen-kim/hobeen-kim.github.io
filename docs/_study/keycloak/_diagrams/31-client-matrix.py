"""CH31 2절 클라이언트마다 켠 것과 끈 것 (light/dark PNG)."""
from _common import diagram

COLUMNS = ("인가 코드", "기기 인증", "서비스\n계정", "PKCE\n요구", "PAR\n요구", "동의\n화면", "토큰\n교환")
# 이름, 자기를 증명하는 것, 위의 일곱 칸, 리프레시 토큰
ROWS = (
    ("새싹농장 웹", "시크릿", "1001000", "30분"),
    ("새싹농장 앱", "없음", "1001000", "30일"),
    ("트랙터 단말기", "열쇠", "0100000", "하루"),
    ("밭 통계 배치", "열쇠", "0010000", "없음"),
    ("수확일지", "시크릿", "1001110", "30일"),
    ("AI 비서", "없음", "1001010", "없음"),
    ("새싹농장 API", "시크릿", "0000001", "없음"),
    ("새싹농장 MCP 서버", "시크릿", "0000001", "없음"),
)
X0, STEP, TOP, ROW = 36.5, 7.6, 39.4, 4.75


def draw(d):
    P = d.P
    d.text(27.2, TOP + 3.2, "자기를\n증명하는 것", size=10, color=P["dim"])
    for i, name in enumerate(COLUMNS):
        d.text(X0 + i * STEP, TOP + 3.2, name, size=10, color=P["dim"])
    d.text(93, TOP + 3.2, "리프레시\n토큰", size=10, color=P["dim"])
    for r, (name, proof, flags, life) in enumerate(ROWS):
        y = TOP - ROW * (r + 0.75)
        if r % 2 == 0:
            d.box(1.4, y - ROW / 2 + 0.25, 97.2, ROW - 0.5, P["chip"], ec=P["chip"], r=0.02)
        if r == 6:
            d.ax.plot([1.4, 98.6], [y + ROW / 2] * 2, color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=3)
        d.text(2.8, y, name, size=11, ha="left")
        d.text(27.2, y, proof, size=10.5, color=P["orange"] if proof == "없음" else P["text"])
        for i, on in enumerate(flags):
            d.ax.scatter([X0 + i * STEP], [y], s=105, zorder=6, linewidths=1.3,
                         facecolors=P["accent"] if on == "1" else "none", edgecolors=P["accent"] if on == "1" else P["edge"])
        d.text(93, y, life, size=10.5)


diagram("31-client-matrix", draw, w=11, h=4.9, ymax=45.6)
