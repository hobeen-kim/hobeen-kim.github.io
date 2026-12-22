"""CH30 3절 마이너를 올리는 날의 순서 (light/dark PNG)."""
from _common import act, msg, note, phase, ret, sequence

sequence("30-upgrade-steps", [
    ("o", "소라\n(운영 담당)", "gray"),
    ("t", "시험 서버", "purple"),
    ("k", "운영 서버", "purple"),
    ("d", "운영 DB", "chip"),
], [
    phase("며칠 전, 시험 서버에서"),
    msg("d", "t", "백업을 시험 DB에 되살린다"),
    act("t", "새 이미지로 띄우고\nDB를 옮기는 시간을 잰다", "purple"),
    msg("o", "t", "로그인, 토큰 갱신,\n배치, Admin API 확인"),
    phase("올리는 날, 운영 서버에서"),
    msg("o", "k", "모두 멈춘다"),
    msg("o", "d", "백업을 뜬다"),
    msg("o", "k", "새 이미지로 한 대만 띄운다"),
    msg("k", "d", "테이블을 고친다"),
    ret("k", "o", "/health/ready가 UP"),
    msg("o", "k", "3번과 똑같이 확인"),
    note("o", "k", "되돌릴지는 여기서 정한다"),
    msg("o", "k", "나머지를 띄우고 문을 연다"),
])
