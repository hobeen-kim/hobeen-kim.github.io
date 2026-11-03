"""23장 3절: 문자열 이어 붙이기로 입력의 따옴표가 SQL 구조를 바꿔 모든 행이 나오는 과정."""
from _common import diagram

MONO = ["Menlo", "Apple SD Gothic Neo"]  # 한글은 고딕으로 대체


def seq(d, x, y, parts, size=8.8):
    """monospace 글자 조각을 이어서 쓰고, 조각마다 (시작 x, 끝 x)를 돌려준다."""
    r = d.fig.canvas.get_renderer()
    inv = d.ax.transData.inverted()
    widths = []
    for n in (20, 40):  # 두 길이의 차이로 글자 폭을 재서 앞뒤 여백을 없앤다
        probe = d.ax.text(0, 0, "M" * n, fontsize=size, family=MONO)
        bb = probe.get_window_extent(renderer=r)
        widths.append(inv.transform((bb.x1, 0))[0] - inv.transform((bb.x0, 0))[0])
        probe.remove()
    cw = (widths[1] - widths[0]) / 20
    spans = []
    for text, color in parts:
        d.ax.text(x, y, text, fontsize=size, family=MONO, color=color,
                  ha="left", va="center", zorder=5)
        spans.append((x, x + cw * len(text)))
        x += cw * len(text)
    return spans


def draw(d):
    P = d.P
    d.fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01)
    T, A, V = P["text"], P["orange"], P["violet"]
    steps = [(48.0, "① 코드"), (38.5, "② 입력"), (28.0, "③ 완성된 SQL"),
             (16.5, "④ DB가 읽는 구조"), (5.5, "⑤ 결과")]
    for i, (y, label) in enumerate(steps):
        d.box(1, y - 3.2, 17, 6.4, P["blue"])
        d.text(9.5, y, label, size=9, weight="bold")
        d.box(20, y - 3.8, 79, 7.6, P["chip"], lw=1.0)
        if i + 1 < len(steps):
            d.arrow(9.5, y - 3.4, 9.5, steps[i + 1][0] + 3.4, lw=1.4)

    # ① 코드: 입력을 문자열에 이어 붙인다
    seq(d, 22, 48.0, [('"... WHERE username = \'" + ', T), ("id", V),
                      (' + "\' AND password = \'" + ', T), ("pw", V), (' + "\'"', T)])
    # ② 입력
    seq(d, 22, 38.5, [("id = ", T), ("admin", A), ("        pw = ", T), ("' OR '1'='1", A)])
    d.text(97.5, 38.5, "주황: 공격자가 넣은 글자", size=7.8, color=A, ha="right")
    # ③ 완성된 SQL
    seq(d, 22, 29.4, [("... WHERE username = '", T), ("admin", A),
                      ("' AND password = '", T), ("' OR '1'='1", A), ("'", T)])
    d.text(22, 25.9, "입력의 첫 따옴표가 개발자가 연 문자열을 닫아 버려, 뒤의 OR가 SQL 문법이 된다",
           size=7.8, color=P["dim"], ha="left")
    # ④ DB가 읽는 구조: AND가 먼저 묶인다
    spans = seq(d, 22, 17.9, [("(username = 'admin' AND password = '')", T),
                              ("   OR   ", A), ("('1' = '1')", T)])
    (a0, a1), _, (b0, b1) = spans
    d.text((a0 + a1) / 2, 14.4, "거짓", size=8.2, color=P["dim"])
    d.text((b0 + b1) / 2, 14.4, "늘 참", size=8.2, color=A, weight="bold")
    d.text(97.5, 17.9, "AND가 OR보다 먼저 묶인다", size=7.8, color=P["dim"], ha="right")
    # ⑤ 결과
    d.text(22, 5.5, "WHERE 전체가 늘 참  →  모든 행이 나온다  →  첫 행(admin)으로 로그인 성공",
           size=9, color=A, ha="left", weight="bold")


diagram("23-sql-injection", draw, w=12, h=5.6, xmax=100, ymax=53)
