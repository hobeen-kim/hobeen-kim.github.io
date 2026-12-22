"""CH02 4절 앱이 할 일을 손으로 대신해 토큰을 받는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note

sequence("02-by-hand", [
    ("u", "브라우저\n(민지)", "gray"),
    ("t", "터미널\n(앱 대신)", "blue"),
    ("k", "Keycloak\n(saessak Realm)", "purple"),
], [
    msg("u", "k", "계정 콘솔에 로그인"),
    act("k", "로그인한 사실을 기억", "purple"),
    msg("u", "k", "farm-web의 로그인 주소를 연다"),
    ret("k", "u", "302 콜백 주소로, 인가 코드를 붙여서"),
    note("u", "t", "8090번에 앱이 없어\n브라우저는 여기서 멈춘다"),
    msg("u", "t", "주소창의 코드를 복사"),
    msg("t", "k", "코드와 시크릿"),
    ret("k", "t", "토큰"),
])
