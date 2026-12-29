"""새싹농장 API. 컨테이너와 쿠버네티스를 연습하려고 만든 작은 서버다."""
import json
import os
import signal
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

VERSION = os.environ.get("APP_VERSION", "dev")
GREETING = os.environ.get("GREETING", "안녕하세요, 새싹농장입니다")
FIELDS = [{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]
ready = threading.Event()   # 켜져 있으면 요청을 받을 준비가 된 것이다
held = []                   # /leak이 붙잡아 둔 메모리


def log(**fields):
    line = {"time": time.strftime("%H:%M:%S"), "pod": socket.gethostname(), **fields}
    print(json.dumps(line, ensure_ascii=False), flush=True)


def db():
    import pg8000.native
    env = os.environ
    return pg8000.native.Connection(env.get("DB_USER", "farm"), host=env["DB_HOST"],
                                    database=env.get("DB_NAME", "farm"), password=env.get("DB_PASSWORD"))


def worklogs(text=None):
    """작업 기록을 하나 적고(text가 있으면) 최근 다섯 건을 돌려준다."""
    con = db()
    con.run("CREATE TABLE IF NOT EXISTS worklog (id serial PRIMARY KEY, body text, at timestamptz DEFAULT now())")
    if text:
        con.run("INSERT INTO worklog (body) VALUES (:body)", body=text)
    rows = con.run("SELECT id, body FROM worklog ORDER BY id DESC LIMIT 5")
    con.close()
    return [{"id": r[0], "body": r[1]} for r in rows]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        arg = {k: v[0] for k, v in parse_qs(url.query).items()}
        status, body = 200, {}
        if url.path == "/":
            body = {"message": GREETING, "version": VERSION, "pod": socket.gethostname()}
        elif url.path == "/fields":
            body = FIELDS
        elif url.path == "/worklogs":
            body = worklogs(arg.get("add"))
        elif url.path == "/healthz":                     # 살아 있는가
            body = {"alive": True}
        elif url.path == "/readyz":                      # 요청을 받아도 되는가
            status, body = (200, {"ready": True}) if ready.is_set() else (503, {"ready": False})
        elif url.path == "/slow":                        # 천천히 답한다
            time.sleep(float(arg.get("s", 5)))
            body = {"slept": arg.get("s", 5)}
        elif url.path == "/burn":                        # CPU를 쓴다
            end = time.process_time() + float(arg.get("ms", 200)) / 1000
            while time.process_time() < end:
                pass
            body = {"burned_ms": arg.get("ms", 200)}
        elif url.path == "/leak":                        # 메모리를 붙잡고 놓지 않는다
            held.append(b"x" * (int(arg.get("mb", 10)) << 20))
            body = {"held_mb": sum(len(h) for h in held) >> 20}
        elif url.path == "/crash":                       # 죽는다
            log(event="crash")
            os._exit(1)
        else:
            status, body = 404, {"error": "없는 주소"}
        data = (json.dumps(body, ensure_ascii=False) + "\n").encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_request(self, code="-", size="-"):
        if not self.path.endswith("z"):                  # 상태를 묻는 요청은 적지 않는다
            log(method=self.command, path=self.path, status=int(code))


def main():
    server = ThreadingHTTPServer(("", int(os.environ.get("PORT", 8080))), Handler)
    server.daemon_threads = False                        # 하던 요청을 마저 끝내고 닫는다

    def stop(signum, frame):
        log(event="stopping", signal=signal.Signals(signum).name)
        ready.clear()
        threading.Thread(target=server.shutdown).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    time.sleep(float(os.environ.get("START_DELAY", 0)))  # 천천히 뜨는 앱을 흉내 낸다
    ready.set()
    log(event="started", version=VERSION)
    server.serve_forever()
    server.server_close()
    log(event="stopped")


if __name__ == "__main__":
    main()
