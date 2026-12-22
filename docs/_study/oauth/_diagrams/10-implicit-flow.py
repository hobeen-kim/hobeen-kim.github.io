"""CH10 1절 코드 흐름이 막히던 자리와 Implicit 흐름 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note, phase

sequence("10-implicit-flow", [
    ("c", "수확일지\n(브라우저의 스크립트)", "blue"),
    ("a", "인가 서버", "purple"),
    ("r", "새싹농장 API", "green"),
], [
    phase("그때의 브라우저에서 인가 코드 흐름을 쓰면"),
    ret("a", "c", "돌아오는 주소 (?code=...)"),
    msg("c", "a", "코드를 토큰으로 바꿔 달라", "orange"),
    note("c", "a", "사이트가 달라서 스크립트는 응답을 읽지 못한다"),
    phase("Implicit 흐름은"),
    ret("a", "c", "돌아오는 주소\n(#access_token=...)"),
    act("c", "# 뒤에서 토큰을 꺼낸다", "blue"),
    msg("c", "r", "작업 기록 요청 (액세스 토큰)"),
    ret("r", "c", "민지의 작업 기록"),
])
