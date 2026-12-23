"""CH90 2절 ISMS-P 인증기준의 세 영역과 101개, 그 가운데 ISMS가 쓰는 80개 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5
YMAX = 49.5
AREA1 = [("기반 마련", 6), ("위험 관리", 4), ("운영", 3), ("점검 및 개선", 3)]
AREA2 = [("정책, 조직, 자산", 3), ("인적 보안", 6), ("외부자 보안", 4), ("물리 보안", 7), ("인증, 권한 관리", 6), ("접근통제", 7),
         ("암호화 적용", 2), ("도입, 개발 보안", 6), ("운영관리", 7), ("보안관리", 9), ("사고 예방, 대응", 5), ("재해복구", 2)]
AREA3 = [("수집", 7), ("보유 및 이용", 5), ("제공", 4), ("파기", 2), ("정보주체 권리보호", 3)]
assert (sum(n for _, n in AREA1), sum(n for _, n in AREA2), sum(n for _, n in AREA3)) == (16, 64, 21)

TOP, ROW = 32.6, 4.5


def draw(d):
    P = d.P
    d.box(0.6, 0.8, 98.8, 47.6, P["bg"], ec=P["edge"], lw=1.6)
    d.text(86.0, 45.4, "ISMS-P 101개", size=SIZE + 1.5, color=P["dim"], weight="bold")
    d.box(2.2, 2.2, 70.6, 40.6, P["bg"], ec=P["accent"], lw=2.0)
    d.text(37.5, 45.4, "ISMS 80개", size=SIZE + 1.5, color=P["accent"], weight="bold")

    def area(x, w, title, total, items, color, cols=1):
        d.box(x, 3.8, w, 37.4, P[color])
        d.text(x + w / 2, 38.2, title, size=SIZE + 0.5, weight="bold")
        rows = -(-len(items) // cols)
        cw = (w - 2) / cols
        for i, (name, n) in enumerate(items):
            cx, y = x + 1 + cw * (i // rows), TOP - ROW * (i % rows)
            d.text(cx + 1.2, y, name, size=SIZE, ha="left")
            d.text(cx + cw - 1.8, y, str(n), size=SIZE, ha="right", color=P["accent"], weight="bold")
        if cols == 2:
            d.ax.plot([x + w / 2] * 2, [TOP - ROW * (rows - 1) - 1.6, TOP + 1.6], color=P["edge"], lw=0.9, zorder=4)
        d.text(x + w / 2, 6.0, f"{total}개", size=SIZE + 0.5, color=P["dim"])

    area(3.6, 21.4, "관리체계 수립 및 운영", 16, AREA1, "purple")
    area(26.6, 44.8, "보호대책 요구사항", 64, AREA2, "blue", cols=2)
    area(74.4, 23.4, "개인정보 처리 단계별 요구사항", 21, AREA3, "green")


diagram("90-criteria-map", draw, w=10, h=YMAX * 0.1, ymax=YMAX)
