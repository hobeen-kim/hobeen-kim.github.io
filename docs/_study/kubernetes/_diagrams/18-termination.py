"""18장 4절: 파드를 지울 때 벌어지는 일 (light/dark PNG)."""
from _common import act, msg, note, ret, sequence

sequence("18-termination", [
    ("u", "소라\n(kubectl)", "gray"),
    ("a", "API 서버", "purple"),
    ("n", "서비스 쪽\n(목록과 규칙)", "green"),
    ("k", "그 노드의\nkubelet", "chip"),
    ("p", "앱\n(1번 프로세스)", "blue"),
], [
    msg("u", "a", "파드를 지워라"),
    act("a", "마감 시각을 적는다", "purple"),
    note("a", "k", "소식을 들은 둘은 서로를 기다리지 않는다"),
    ret("a", "n", "끝나는 중이다"),
    ret("a", "k", "끝나는 중이다"),
    act("n", "목록에서 빼고 노드마다\n규칙을 고친다", "green"),
    msg("k", "p", "SIGTERM"),
    act("p", "하던 일을 마치고\n스스로 끝난다", "blue"),
    msg("k", "p", "마감까지 남아 있으면\nSIGKILL", "orange"),
    msg("k", "a", "다 끝났다. 지워도 된다"),
], w=11)
