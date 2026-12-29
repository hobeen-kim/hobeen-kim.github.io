"""45장 3절: 디플로이먼트는 만들어지고, 그 틀로 만드는 파드가 네임스페이스의 라벨에 걸려 막히는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("45-quiet-reject", [
    ("u", "개발자", "gray"),
    ("a", "API 서버", "purple"),
    ("c", "레플리카셋\n컨트롤러", "purple"),
], [
    msg("u", "a", "디플로이먼트 만들기"),
    ret("a", "u", "경고와 함께 created"),
    phase("잠시 뒤"),
    msg("c", "a", "틀대로 파드 만들기"),
    act("a", "네임스페이스의 라벨이\n restricted인지 본다", "purple"),
    ret("a", "c", "violates PodSecurity", "orange"),
    msg("c", "a", "이벤트 FailedCreate 적기"),
    msg("u", "a", "왜 안 뜨지?\n레플리카셋의 이벤트 읽기"),
], w=9.5)
