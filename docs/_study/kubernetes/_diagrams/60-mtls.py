"""60장 4절: 프록시가 istiod에게 인증서를 받아 두고, 연결할 때 서로 내밀어 확인한다 (light/dark PNG)."""
from _common import act, msg, note, phase, ret, sequence

sequence("60-mtls", [
    ("w", "farm-web의\n프록시", "green"),
    ("i", "istiod", "purple"),
    ("a", "farm-api의\n프록시", "green"),
], [
    msg("w", "i", "서비스 어카운트의 토큰과\n인증서 신청"),
    ret("i", "w", "farm-web이라고 적힌\n인증서(하루짜리)"),
    note("i", "a", "farm-api 쪽도 같은 일을 해 둔다"),
    phase("요청이 있을 때"),
    msg("w", "a", "연결하자"),
    ret("a", "w", "내 인증서(farm-api)"),
    act("w", "farm-api가\n맞는지 확인", "green"),
    msg("w", "a", "내 인증서(farm-web)"),
    act("a", "farm-web을\n받아도 되는지 확인", "green"),
    msg("w", "a", "암호화한 GET /fields"),
])
