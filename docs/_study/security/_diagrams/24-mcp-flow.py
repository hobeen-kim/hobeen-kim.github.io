"""AI 코딩 도구가 MCP 서버를 거쳐 개발용 DB를 조회하는 순서. 2번과 7번이 모델이 읽는 남의 글이다 (light/dark PNG)."""
from _common import act, msg, note, ret, sequence

sequence("24-mcp-flow", [
    ("u", "개발자", "gray"),
    ("t", "AI 코딩 도구\n(모델)", "blue"),
    ("s", "MCP 서버\n(내 컴퓨터의 프로그램)", "purple"),
    ("d", "개발용\n데이터베이스", "green"),
], [
    msg("t", "s", "설정에 적힌\n명령으로 띄운다"),
    ret("s", "t", "도구의 이름과 설명", "orange"),
    msg("u", "t", "기록이 왜 두 번\n들어갔는지 봐 줘"),
    msg("t", "s", "조회 도구를\n부른다"),
    msg("s", "d", "조회"),
    ret("d", "s", "결과"),
    ret("s", "t", "결과", "orange"),
    ret("t", "u", "까닭을 설명한다"),
], w=10)
