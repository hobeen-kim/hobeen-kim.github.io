"""CH70 5절 결합 형식 접근 로그 한 줄의 아홉 칸 (light/dark PNG)."""
from _common import fields

fields("70-access-log-line", [
    [("198.51.100.77\n클라이언트", 22), ("-\nidentd", 13), ("-\nHTTP 인증 이름", 23),
     ("[22/Dec/2026:10:15:02 +0900]\n시각", 42)],
    [("\"GET /orders?id=20418 HTTP/1.1\"\n요청줄(메서드, 주소, 판)", 54, "accent"),
     ("200\n상태 코드", 20, "accent"), ("5120\n보낸 바이트", 26, "accent")],
    [("\"https://www.saessak.example/list\"\nReferer(바로 앞의 쪽)", 57),
     ("\"Mozilla/5.0\"\nUser-Agent(브라우저)", 43)],
], bits=100, ruler=False, w=10, size=11.5, side=["1~4", "5~7", "8~9"])
