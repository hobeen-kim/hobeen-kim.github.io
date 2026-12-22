"""CH27 2절 인가 요청을 먼저 맡기고 접수 번호만 브라우저에 들려 보내는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note

sequence("27-par-flow", [
    ("u", "브라우저\n(민지)", "gray"),
    ("c", "수확일지\n(클라이언트)", "blue"),
    ("a", "인가 서버", "purple"),
], [
    msg("u", "c", "새싹농장 연결을 누른다"),
    msg("c", "a", "인가 요청의 값 전부 + 시크릿", "violet"),
    act("a", "앱을 확인하고\n요청을 검사한다", "purple"),
    ret("a", "c", "request_uri (60초)", "violet"),
    ret("c", "u", "302 이 주소로 가라\n(client_id, request_uri)"),
    msg("u", "a", "인가 요청 (client_id, request_uri)"),
    act("a", "맡아 둔 요청을 꺼내\n로그인과 동의를 받는다", "purple"),
    ret("a", "u", "302 수확일지로 가라 (code)"),
    msg("u", "c", "code"),
    msg("c", "a", "토큰 요청 (code, code_verifier, 시크릿)"),
    ret("a", "c", "액세스 토큰"),
])
