"""CH16 5절 DPoP로 토큰을 받고 쓰는 순서, 토큰만 훔친 공격자가 막히는 자리 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("16-dpop", [
    ("c", "새싹농장 앱", "blue"),
    ("a", "인가 서버", "purple"),
    ("r", "새싹농장 API", "green"),
    ("x", "공격자", "brown"),
], [
    act("c", "열쇠 한 쌍을 만든다", "blue"),
    msg("c", "a", "토큰 요청 + 증명"),
    act("a", "공개 키의 지문을\n토큰에 적는다", "purple"),
    ret("a", "c", "묶인 액세스 토큰"),
    msg("c", "r", "액세스 토큰 + 새로 만든 증명 (ath 포함)"),
    act("r", "증명의 열쇠와 토큰의 지문,\n주소, 메서드, ath를 맞춰 본다", "green"),
    ret("r", "c", "민지의 밭 정보"),
    phase("액세스 토큰이 새어 나가면"),
    msg("x", "r", "훔친 토큰 +\n자기 열쇠의 증명", "orange"),
    ret("r", "x", "401 (지문이 다르다)"),
])
