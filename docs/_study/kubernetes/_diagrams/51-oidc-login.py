"""51장 4절: 로그인 서버가 내준 짧은 토큰으로 들어가고, 계정을 끄면 새 토큰이 나오지 않는다 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("51-oidc-login", [
    ("k", "개발자의\nkubectl", "gray"),
    ("l", "회사의\n로그인 서버", "gray"),
    ("a", "API 서버", "purple"),
], [
    msg("k", "l", "회사 계정으로 로그인"),
    ret("l", "k", "몇 분짜리 토큰\n(이름, 그룹, 서명)"),
    msg("k", "a", "파드 목록을 달라 (토큰을 함께 보냄)"),
    act("a", "로그인 서버의\n공개 키로 확인", "purple"),
    ret("a", "k", "파드 목록"),
    phase("개발자가 떠나 계정을 끈 뒤"),
    msg("k", "l", "새 토큰을 달라", "orange"),
    ret("l", "k", "거절", "orange"),
    msg("k", "a", "남아 있던 토큰", "orange"),
    ret("a", "k", "만료가 지나면 401", "orange"),
], w=9.5)
