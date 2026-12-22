"""CH26 5절 API가 더 센 로그인을 요구할 때의 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("26-stepup", [
    ("b", "브라우저\n(민지)", "gray"),
    ("w", "새싹농장 웹", "blue"),
    ("a", "인가 서버", "purple"),
    ("r", "새싹농장 API", "green"),
], [
    msg("b", "w", "밭 넘기기"),
    msg("w", "r", "토큰(acr 1)을 붙여 요청"),
    ret("r", "w", "401, acr_values=phr"),
    ret("w", "b", "인가 서버로\n보낸다"),
    msg("b", "a", "인가 요청 (acr_values=phr)"),
    act("a", "Passkey로 확인한다", "purple"),
    ret("a", "w", "새 토큰\n(acr phr)"),
    msg("w", "r", "새 토큰을 붙여 다시 요청"),
    ret("r", "w", "200"),
])
