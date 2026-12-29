"""47장 1절: 빌드 서버가 다이제스트에 서명하고, 태그가 옮겨지면 확인에서 걸린다 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("47-signature", [
    ("b", "빌드 서버\n(개인 키)", "blue"),
    ("r", "레지스트리", "brown"),
    ("s", "확인하는 쪽\n(공개 키)", "purple"),
    ("x", "올릴 권한을\n훔친 사람", "gray"),
], [
    msg("b", "r", "farm-api:1.0 올리기"),
    msg("b", "r", "다이제스트에 한 서명 올리기"),
    msg("s", "r", "1.0과 그 서명을 달라"),
    ret("r", "s", "다이제스트와 서명"),
    act("s", "공개 키로 확인:\n맞다", "purple"),
    phase("누가 1.0을 다른 이미지로 옮긴 뒤"),
    msg("x", "r", "다른 이미지를 1.0으로 올리기", "orange"),
    msg("s", "r", "1.0과 그 서명을 달라"),
    ret("r", "s", "다른 다이제스트, 서명 없음", "orange"),
    act("s", "거절한다", "purple"),
], w=10)
