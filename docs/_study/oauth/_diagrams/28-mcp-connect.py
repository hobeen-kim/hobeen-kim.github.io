"""CH28 2절 처음 보는 MCP 서버에 AI 비서가 연결되는 순서. 새로 생긴 걸음은 보라색 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("28-mcp-connect", [
    ("u", "브라우저\n(민지)", "gray"),
    ("c", "AI 비서\n(클라이언트)", "blue"),
    ("m", "MCP 서버\n(자원 서버)", "green"),
    ("a", "인가 서버", "purple"),
], [
    phase("새로 생긴 걸음: 로그인할 곳을 알아낸다"),
    msg("c", "m", "도구 목록을 달라\n(토큰 없음)", "violet"),
    ret("m", "c", "401\n(안내 문서의 주소)", "violet"),
    msg("c", "m", "안내 문서를 달라", "violet"),
    ret("m", "c", "인가 서버의 주소,\n쓸 수 있는 스코프", "violet"),
    msg("c", "a", "설정 문서를 달라", "violet"),
    ret("a", "c", "주소 목록, PKCE를 받는지", "violet"),
    phase("이미 배운 걸음: 6장과 7장의 흐름"),
    msg("c", "u", "인가 요청 주소를 연다\n(challenge, resource)"),
    act("a", "민지에게 로그인과\n동의를 받는다", "purple"),
    ret("a", "c", "code (브라우저를 거쳐서)"),
    msg("c", "a", "토큰 요청 (code, verifier, resource)"),
    ret("a", "c", "액세스 토큰 (aud: MCP 서버)"),
    msg("c", "m", "도구 목록을 달라\n+ 액세스 토큰"),
])
