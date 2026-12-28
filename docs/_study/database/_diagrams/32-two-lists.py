"""32장 1절: 서로 상관없는 두 목록을 한 테이블에 담았을 때와 나눴을 때, 고추 하나가 늘면 더할 행."""
from _common import ROW_H, cell, diagram, table

NEW = "고추"


def added(d, x, y, values, widths):
    """새로 더할 행. 점선 테두리에 달라진 칸만 주황 글씨다."""
    for w, s in zip(widths, values):
        cell(d, x, y, w, s, d.P["bg"], color=d.P["orange"] if s == NEW else None, ls=(0, (3, 3)))
        x += w


def draw(d):
    P, top, gap = d.P, 27.6, 1.0
    w3 = (11, 10, 10)
    one = [("1042", "토마토", "문자"), ("1042", "토마토", "메일"), ("1042", "딸기", "문자"), ("1042", "딸기", "메일")]
    table(d, 1, top, "member_news", ("member_id", "crop", "channel"), one, w3)
    y = top - ROW_H * 5 - gap
    for i, channel in enumerate(("문자", "메일")):
        added(d, 1, y - ROW_H * (i + 1), ("1042", NEW, channel), w3)
    d.text(34, y - ROW_H - 0.1, "더할 행 2개", size=10, color=P["orange"], ha="left")

    w2 = (11, 10)
    table(d, 54, top, "member_crop", ("member_id", "crop"), [("1042", "토마토"), ("1042", "딸기")], w2)
    added(d, 54, top - ROW_H * 3 - gap - ROW_H, ("1042", NEW), w2)
    d.text(54, top - ROW_H * 4 - gap - 2.0, "더할 행 1개", size=10, color=P["orange"], ha="left")
    table(d, 78, top, "member_channel", ("member_id", "channel"), [("1042", "문자"), ("1042", "메일")], w2)


diagram("32-two-lists", draw, w=10, h=3.1, xmax=100, ymax=31)
