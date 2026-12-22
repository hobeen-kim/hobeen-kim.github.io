"""CH11 6절 민지가 준호에게 밭을 나눠 주는 순서. 티켓은 Keycloak이 내준다 (light/dark PNG)."""
from _common import sequence, msg, ret, phase

sequence("11-uma-flow", [
    ("m", "민지\n(계정 콘솔)", "gray"),
    ("w", "새싹농장 웹\n(준호)", "blue"),
    ("a", "새싹농장 API", "green"),
    ("k", "Keycloak", "purple"),
], [
    msg("w", "a", "5번 밭 보기"),
    msg("a", "k", "5번 밭 보기의\n티켓을 달라"),
    ret("k", "a", "201, 티켓"),
    ret("a", "w", "401, 티켓"),
    msg("w", "k", "티켓과 준호의 토큰"),
    ret("k", "w", "403, request_submitted (민지에게 전했다)", "orange"),
    phase("민지가 요청을 보고 수락한다"),
    msg("m", "k", "준호에게 view를 준다"),
    phase("준호가 다시 누른다"),
    msg("w", "k", "티켓과 준호의 토큰"),
    ret("k", "w", "200, 허락이 적힌 토큰(RPT)"),
    msg("w", "a", "5번 밭 보기\n(RPT)"),
    ret("a", "w", "200, 5번 밭"),
])
