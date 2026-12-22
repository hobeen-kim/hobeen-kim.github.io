"""CH21 2절 물음과 답이 서로 다른 요청에서 처리되는 순서 (light/dark PNG)."""
from _common import act, msg, note, ret, sequence

sequence("21-question-answer", [
    ("u", "브라우저\n(준호)", "gray"),
    ("k", "Keycloak의\n인증 흐름", "purple"),
    ("s", "사번 확인 단계\n(우리 코드)", "blue"),
], [
    msg("u", "k", "아이디와 비밀번호"),
    act("k", "비밀번호를 확인하고\n누구인지 정한다", "purple"),
    msg("k", "s", "authenticate()"),
    ret("s", "k", "challenge(사번을 묻는 화면)"),
    ret("k", "u", "사번을 묻는 화면"),
    note("u", "s", "첫 요청이 끝난다. 우리 코드의 객체도 함께 사라진다"),
    msg("u", "k", "사번 2042"),
    msg("k", "s", "action()"),
    act("s", "이 사람의 사번과\n견준다", "blue"),
    ret("s", "k", "맞으면 success()\n틀리면 failureChallenge()"),
    ret("k", "u", "다음 단계로 가거나\n같은 화면을 다시"),
], w=9.5)
