#!/usr/bin/env python3
"""장의 ```text 블록 가운데 A>, B>, C>로 시작하는 두 창 실험을 적힌 차례대로 돌린다.

    LAB_BIN={실습 도구 폴더} python3 .claude/study/database/env/replay.py {장.md} {DB} [my|pg] [블록 번호 ...]

LAB_BIN에는 `d`가 있어야 한다. 실습용 가상 머신의 도커를 부르는 작은 셸 스크립트다. 컨테이너 이름은
MY_CONTAINER(기본 study-mysql)와 PG_CONTAINER(기본 study-postgres)로 바꾼다. 부하를 주거나 서버를 죽이는
실험은 자기 컨테이너에서 한다. 공용 서버에는 한꺼번에 다섯까지만 접속한다.

문장마다 답을 찍고, 2초 안에 답이 없으면 "기다린다"고 적는다. 블록이 끝나면 A, B, C의 차례로 ROLLBACK한다.
블록 사이에는 상태를 잇지 않는다(앞 블록에서 연 트랜잭션이 필요하면 carry에 적는다).
"""
import os, queue, re, subprocess, sys, threading, time

LAB = os.environ["LAB_BIN"]
MY = os.environ.get("MY_CONTAINER", "study-mysql")
PG = os.environ.get("PG_CONTAINER", "study-postgres")
path, db = sys.argv[1], sys.argv[2]
kind = sys.argv[3] if len(sys.argv) > 3 else "my"
only = {int(x) for x in sys.argv[4:]}


class Session:
    def __init__(self, name):
        self.name, self.n, self.q = name, 0, queue.Queue()
        cmd = ([f"{LAB}/d", "exec", "-i", "-e", "MYSQL_PWD=study", MY, "mysql", "-uroot", "--force", "--unbuffered", "-N", db]
               if kind == "my" else [f"{LAB}/d", "exec", "-i", PG, "psql", "-U", "postgres", "-qAt", db])
        self.p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        threading.Thread(target=self._read, daemon=True).start()
        self.pending = None

    def _read(self):
        for line in self.p.stdout:
            self.q.put(line.rstrip("\n"))

    def send(self, sql):
        self.n += 1
        self.pending = f"<<{self.name}{self.n}>>"
        self.p.stdin.write(sql + "\nSELECT '" + self.pending + "';\n")
        self.p.stdin.flush()
        return self.wait(2.0)

    def wait(self, limit):
        out, end = [], time.time() + limit
        while time.time() < end:
            try:
                line = self.q.get(timeout=max(end - time.time(), 0.01))
            except queue.Empty:
                break
            if line == self.pending:
                self.pending = None
                return out
            out.append(line)
        return out + ["... 기다린다"]


def blocks(text):
    for b in re.findall(r"```text\n(.*?)```", text, re.S):
        if re.match(r"[A-D]> ", b):
            yield b


def statements(block):
    cur = None
    for line in block.split("\n"):
        m = re.match(r"([A-D])> (.*)", line)
        if m:
            if cur:
                yield cur
            cur = [m.group(1), m.group(2), []]
        elif line.strip().startswith("--"):
            cur[2].append(line.strip()[3:])
        elif line.strip() and cur:
            cur[1] += " " + line.strip()
    if cur:
        yield cur


for i, block in enumerate(blocks(open(path, encoding="utf-8").read()), 1):
    if only and i not in only:
        continue
    print(f"=== 블록 {i}")
    ses = {}
    for who, sql, doc in statements(block):
        s = ses.setdefault(who, None) or Session(who)
        ses[who] = s
        got = s.send(sql)
        print(f"{who}> {sql[:88]}\n     글: {doc}\n     실제: {got}")
    for who in sorted(ses):
        s = ses[who]
        if s.pending:
            print(f"  ({who}가 기다리던 것: {s.wait(25)})")
        if not s.pending:
            s.send("ROLLBACK;")
            print(f"  {who} ROLLBACK")
    for s in ses.values():
        s.p.stdin.close()
        s.p.wait(timeout=20)
