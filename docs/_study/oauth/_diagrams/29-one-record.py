"""CH29 7절 준호의 작업 기록 하나가 휴대폰에서 API와 알림 서비스까지 가는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("29-one-record", [
    ("p", "새싹농장 앱\n(준호의 휴대폰)", "blue"),
    ("k", "인가 서버", "purple"),
    ("a", "새싹농장 API", "green"),
    ("n", "알림 서비스", "green"),
], [
    phase("지난주 월요일"),
    msg("p", "k", "브라우저를 띄워\n인가 요청"),
    act("k", "조합 계정으로\n준호를 확인", "purple"),
    ret("k", "p", "앱 링크로 코드"),
    msg("p", "k", "코드와 verifier"),
    ret("k", "p", "액세스 토큰,\n리프레시 토큰 A"),
    phase("오늘 낮, 3번 밭"),
    msg("p", "k", "리프레시 토큰 A"),
    ret("k", "p", "새 액세스 토큰,\n리프레시 토큰 B"),
    msg("p", "a", "POST /fields/3/worklogs\n새 액세스 토큰"),
    act("a", "여섯 가지를 확인하고\n기록을 저장", "green"),
    ret("a", "p", "201"),
    msg("a", "k", "토큰을\n알림용으로 바꿈"),
    msg("a", "n", "알림 부탁,\n바꾼 토큰"),
], w=10.5)
