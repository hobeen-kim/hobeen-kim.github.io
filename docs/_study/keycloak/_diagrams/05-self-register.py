"""CH05 6절 앱이 등록용 토큰으로 스스로 등록하고, 수정용 토큰으로 고치는 순서 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("05-self-register", [
    ("m", "소라\n(관리자)", "gray"),
    ("c", "등록하려는 앱", "blue"),
    ("k", "Keycloak", "purple"),
], [
    msg("m", "k", "등록용 토큰을 만든다. 2번, 1일"),
    ret("k", "m", "Initial access token"),
    msg("m", "c", "토큰을 건넨다"),
    msg("c", "k", "앱의 이름과 돌아올 주소\n+ 등록용 토큰"),
    act("k", "남은 횟수와\n등록 정책을 확인", "purple"),
    ret("k", "c", "client_id, client_secret,\n수정용 토큰"),
    phase("돌아올 주소가 바뀐 날"),
    msg("c", "k", "바뀐 주소\n+ 수정용 토큰"),
    ret("k", "c", "새 수정용 토큰.\n옛것은 못 쓴다"),
])
