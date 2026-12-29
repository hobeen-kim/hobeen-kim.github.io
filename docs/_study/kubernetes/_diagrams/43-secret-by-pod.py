"""43장 5절: 시크릿을 읽을 수 없는 개발자가 디플로이먼트를 거쳐 값을 보게 되는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("43-secret-by-pod", [
    ("u", "개발자 dev", "gray"),
    ("a", "API 서버", "purple"),
    ("k", "노드의\nkubelet", "chip"),
    ("p", "파드\ndb-check", "blue"),
], [
    msg("u", "a", "시크릿 farm-db 읽기", "orange"),
    ret("a", "u", "403", "orange"),
    phase("다른 길로"),
    msg("u", "a", "디플로이먼트 만들기"),
    act("a", "만들어도 되는\n사람인지만 확인", "purple"),
    msg("k", "a", "이 파드가 쓸\n시크릿 읽기"),
    ret("a", "k", "값"),
    msg("k", "p", "환경 변수로\n넣어 띄우기"),
    msg("u", "a", "파드의 로그 읽기"),
    ret("a", "u", "DB_PASSWORD=…"),
], w=10)
