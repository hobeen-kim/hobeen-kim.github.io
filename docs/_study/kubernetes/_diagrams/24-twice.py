"""24장 2절: 통계를 적은 뒤 끝났다고 알리기 전에 죽으면 새 파드가 같은 통계를 한 번 더 적는다 (light/dark PNG)."""
from _common import act, msg, note, sequence

sequence("24-twice", [
    ("j", "잡 컨트롤러", "purple"),
    ("p", "첫 파드", "blue"),
    ("q", "새 파드", "blue"),
    ("t", "통계 표", "brown"),
], [
    msg("j", "p", "만든다"),
    msg("p", "t", "12월 28일 통계를 적는다"),
    act("p", "노드가 죽는다", "gray"),
    note("j", "p", "끝났다는 소식이 없다"),
    msg("j", "q", "다시 만든다"),
    msg("q", "t", "12월 28일 통계를\n또 적는다", "orange"),
    act("t", "같은 날이 두 줄", "brown"),
])
