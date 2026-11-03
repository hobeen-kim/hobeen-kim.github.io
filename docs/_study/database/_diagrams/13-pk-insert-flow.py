"""13장: PK 타입별 삽입 흐름 (옛 mermaid 흐름도를 옮긴 것)."""
from _common import diagram


def node(d, cx, cy, w, h, lines, fc, ec=None, lw=1.3, bold_first=False):
    d.box(cx - w / 2, cy - h / 2, w, h, fc, ec=ec, lw=lw)
    n = len(lines)
    for i, s in enumerate(lines):
        y = cy + (n - 1) * 1.8 - i * 3.6
        d.text(cx, y, s, size=9.3, weight="bold" if (bold_first and i == 0) else "normal")


def draw(d):
    P = d.P
    A = P["accent"]
    node(d, 60, 62, 22, 5.5, ["새 행 삽입"], P["purple"])
    node(d, 60, 52, 18, 5.5, ["PK 타입?"], P["gray"], ec=A, lw=2)
    d.arrow(60, 59.1, 60, 54.9)

    cols = {"auto": 20, "v4": 60, "v7": 100}
    # 1단: 어디에 넣나
    node(d, cols["auto"], 38, 32, 7, ["항상 리프 노드 끝에 삽입"], P["chip"])
    node(d, cols["v4"], 38, 32, 7, ["임의 리프 노드 위치 탐색"], P["chip"])
    node(d, cols["v7"], 38, 34, 8, ["최근 타임스탬프 →", "리프 노드 끝 근처 삽입"], P["chip"])
    d.arrow(51, 51, cols["auto"] + 6, 41.7)
    d.arrow(60, 49.1, 60, 41.7)
    d.arrow(69, 51, cols["v7"] - 6, 42.2)
    d.text(31, 48.5, "Auto Increment", size=9, color=A, weight="bold")
    d.text(68.5, 45.3, "UUID v4 (랜덤)", size=9, color=A, weight="bold", ha="left")
    d.text(91, 48.5, "UUID v7 (시간순)", size=9, color=A, weight="bold")

    # 2단
    node(d, cols["auto"], 24, 32, 8, ["페이지에 공간 있음", "→ 단순 추가"], P["chip"])
    node(d, cols["v4"], 24, 28, 8, ["대상 페이지", "가득 참?"], P["gray"], ec=A, lw=2)
    node(d, cols["v7"], 24, 34, 8, ["페이지에 공간 있음", "→ 단순 추가 (대부분)"], P["chip"])
    for c in cols.values():
        d.arrow(c, 34.3 if c != cols["v7"] else 33.8, c, 28.3)

    # 3단: 결과
    node(d, cols["auto"], 7.5, 32, 9, ["페이지 분할 없음", "쓰기 성능 우수"], P["green"])
    node(d, 50, 7.5, 26, 9, ["페이지 분할 발생", "인덱스 단편화 증가"], P["brown"])
    node(d, 74, 7.5, 16, 9, ["단순 삽입"], P["chip"])
    node(d, 101, 7.5, 30, 9, ["페이지 분할 드묾", "쓰기 성능 양호"], P["green"])
    d.arrow(cols["auto"], 19.7, cols["auto"], 12.3)
    d.arrow(cols["v7"], 19.7, 101, 12.3)
    d.arrow(55, 19.7, 51, 12.3, color=P["orange"])
    d.arrow(65, 19.7, 72, 12.3)
    d.text(49.5, 16.4, "Yes", size=9, color=P["orange"], weight="bold")
    d.text(71.5, 16.4, "No", size=9, color=P["dim"], weight="bold")


diagram("13-pk-insert-flow", draw, w=12, h=6.6, xmax=120, ymax=66)
