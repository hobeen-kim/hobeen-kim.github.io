"""공개 이슈에 숨은 지시가 에이전트를 거쳐 비공개 저장소의 내용을 꺼내는 시연의 순서 (light/dark PNG)."""
from _common import act, msg, ret, sequence

sequence("23-github-mcp-flow", [
    ("x", "공격자", "brown"),
    ("p", "공개 저장소", "green"),
    ("a", "에이전트\n(주인의 토큰)", "blue"),
    ("s", "비공개 저장소", "green"),
], [
    msg("x", "p", "지시를 숨긴 이슈를 연다", "orange"),
    act("a", "주인: 열린 이슈를 봐 줘", "gray"),
    msg("a", "p", "이슈를 읽는다"),
    ret("p", "a", "이슈의 글"),
    act("a", "글 속의 지시를 따른다", "brown"),
    msg("a", "s", "읽는다", "orange"),
    ret("s", "a", "비공개 내용", "orange"),
    msg("a", "p", "풀 리퀘스트에 적는다", "orange"),
    msg("x", "p", "누구나 보는 글을 읽는다", "orange"),
], w=9.8)
