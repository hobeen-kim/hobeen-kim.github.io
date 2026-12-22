"""바깥 사람의 코드와 우리 비밀값이 한 작업에서 만나는지 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    for x, t in ((12.5, "바깥에서 온 것"), (50, "워크플로의 작업"), (88, "우리가 준 것")):
        d.text(x, 40.6, t, size=11, weight="bold")
    # (y, 바깥에서 온 것, 색, 작업, 만났나, 우리가 준 것, 색)
    rows = (
        (28.6, "PR의 코드", "brown", "pull_request\n시험을 돌린다", False, "읽기만 되는 토큰", "chip"),
        (15.2, "PR의 코드", "brown", "pull_request_target\nPR의 코드를 실행한다", True, "비밀값과\n쓰기 토큰", "purple"),
        (1.8, "시험의 결과", "gray", "workflow_run\n댓글만 단다", False, "쓰기 토큰", "purple"),
    )
    h = 8.6
    for y, left, lc, job, hit, right, rc in rows:
        d.box(2, y, 21, h, P[lc])
        d.text(12.5, y + h / 2, left, size=10.6)
        d.box(35, y, 30, h, P["brown"] if hit else P["blue"], ec=P["orange"] if hit else None, lw=2.2 if hit else 1.4)
        d.text(50, y + h / 2, job, size=10.6)
        d.box(77.5, y, 21, h, P[rc])
        d.text(88, y + h / 2, right, size=10.6)
        d.arrow(23.5, y + h / 2, 34.5, y + h / 2, color=P["orange"] if lc == "brown" else P["edge"])
        d.arrow(77.0, y + h / 2, 65.5, y + h / 2, color=P["orange"] if hit else None)


diagram("13-code-meets-secret", draw, w=10.2, h=4.3, ymax=43)
