"""18장: UPDATE 한 번이 남기는 기록. 언두 로그(바꾸기 전 값), 바뀐 페이지, 리두 로그(바꾼 내용)."""
from _common import diagram


def card(d, x, w, title, color, body, use, use_color):
    P = d.P
    d.box(x, 2.0, w, 25.0, P["chip"], lw=1.4)
    d.box(x, 20.5, w, 6.5, P[color], lw=1.4)
    d.text(x + w / 2, 23.75, title, size=11.5, weight="bold")
    d.text(x + w / 2, 14.6, body, size=10.5)
    d.text(x + w / 2, 6.6, use, size=9.5, color=use_color, weight="bold")


def draw(d):
    P = d.P
    d.box(27, 36.5, 46, 9.5, P["blue"], lw=1.6)
    d.text(50, 41.25, "UPDATE accounts SET balance = 900000\nWHERE id = 1      (원래 값 1000000)", size=11)
    cw = 30.0
    xs = [2.0, 35.0, 68.0]
    card(d, xs[0], cw, "언두 로그 (undo log)", "brown",
         "id 1의 balance를\n1000000으로 되돌리는 법", "쓰임: ROLLBACK, 장애 뒤 미완료 취소,\n다른 트랜잭션에 옛 값 보여 주기",
         P["orange"])
    card(d, xs[1], cw, "버퍼 풀의 페이지", "gray",
         "id 1: balance 900000\n(더티 페이지)", "쓰임: 지금 읽고 쓰는 데이터.\n디스크에는 나중에 쓴다", P["dim"])
    card(d, xs[2], cw, "리두 로그 (redo log)", "green",
         "id 1의 balance를\n900000으로 바꿨다", "쓰임: 장애 뒤\n커밋된 변경 다시 적용", P["accent"])
    for x, label in zip(xs, ("바꾸기 전 값", "메모리에서 수정", "바꾼 내용")):
        d.arrow(50, 36.3, x + cw / 2, 27.3, color=P["edge"], lw=1.6)
    d.text(23.0, 32.6, "바꾸기 전 값", size=9.5, color=P["dim"])
    d.text(55.5, 31.8, "메모리에서 수정", size=9.5, color=P["dim"], ha="left")
    d.text(77.0, 32.6, "바꾼 내용", size=9.5, color=P["dim"])


diagram("18-undo-redo", draw, w=12, h=4.9, xmax=100, ymax=47.5)
