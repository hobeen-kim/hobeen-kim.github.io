#!/usr/bin/env python3
"""장의 SQL 블록을 다시 돌려, 바로 뒤에 실은 결과 표와 맞는지 본다.

    LAB_BIN={실습 도구 폴더} python3 .claude/study/database/env/check_sql.py {장.md} [DB 이름, 기본 shop]

LAB_BIN에는 `my`와 `pg`가 있어야 한다. 둘은 표준 입력의 SQL을 MySQL과 PostgreSQL에서 돌리는 작은 셸 스크립트다.
계정을 만들거나 전역 설정을 바꾸는 문장은 여럿이 쓰는 서버에 남으므로 OWN_SERVER=1일 때만 돌린다.

- SQL 블록 다음에 오는 첫 표가 그 결과라고 본다. 사이에 다른 코드 블록이나 제목이 있으면 견주지 않는다.
- "…"만 든 행은 줄인 자리다. 앞과 뒤의 행이 맞는지만 본다.
- @tab PostgreSQL 아래의 블록은 PostgreSQL에서만, @tab MySQL 아래의 블록은 MySQL에서만 돌린다. 나머지는 둘 다 돌린다.
"""
import csv
import io
import os
import re
import subprocess
import sys

BIN = os.environ["LAB_BIN"]
path, db = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "shop")
lines = open(path, encoding="utf-8").read().split("\n")
CHANGES = re.compile(r"^\s*(INSERT|UPDATE|DELETE|REPLACE|MERGE|TRUNCATE|CREATE|ALTER|DROP|RENAME|GRANT|REVOKE|LOAD|CALL)\b", re.I | re.M)
SHARED = {"shop", "shop_big"}   # 여럿이 함께 읽는 데이터베이스. 고치는 문장은 돌리지 않는다
# 데이터베이스 하나가 아니라 서버 전체를 바꾸는 문장. LAB_BIN이 자기 컨테이너를 가리킬 때만 OWN_SERVER=1로 돌린다
SERVER = re.compile(r"^\s*(SET\s+(GLOBAL|PERSIST)|(CREATE|ALTER|DROP|RENAME)\s+(USER|ROLE|DATABASE)|ALTER\s+SYSTEM|GRANT|REVOKE|INSTALL|UNINSTALL|KILL|SHUTDOWN|FLUSH|RESET|PURGE)\b", re.I | re.M)
OWN = os.environ.get("OWN_SERVER") == "1"


def run(kind, sql):
    if kind == "my":
        r = subprocess.run([f"{BIN}/my", db], input=sql, capture_output=True, text=True, timeout=55)
        if r.returncode:
            return None, r.stderr.strip()
        rows = [[c.strip() for c in l.strip("|").split("|")] for l in r.stdout.split("\n") if l.startswith("|")]
        return rows, ""
    r = subprocess.run([f"{BIN}/pg", db, "-q", "--csv", "-P", "null=NULL"], input=sql, capture_output=True, text=True, timeout=55)
    if r.returncode:
        return None, r.stderr.strip()
    return [row for row in csv.reader(io.StringIO(r.stdout))], ""


def table_after(i):
    """i줄 다음에 오는 표. 코드 블록이나 제목을 만나면 없는 것으로 본다."""
    while i < len(lines):
        l = lines[i].strip()
        if l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append([c.strip().replace("`", "") for c in lines[i].strip().strip("|").split("|")])
                i += 1
            return [rows[0]] + rows[2:]
        if l.startswith(("```", "#")):
            return None
        i += 1
    return None


def same(doc, real):
    body, got = doc[1:], real[1:]
    cut = next((k for k, r in enumerate(body) if set(r) == {"…"}), None)
    if cut is None:
        return body == got
    tail = body[cut + 1:]
    return got[:cut] == body[:cut] and (not tail or got[-len(tail):] == tail) and len(got) > len(body) - 1


tab, i, n = None, 0, 0
while i < len(lines):
    l = lines[i].strip()
    if l.startswith("@tab"):
        tab = l[4:].strip()
    elif l == ":::":
        tab = None
    if l == "```sql":
        start = i + 1
        i += 1
        while lines[i].strip() != "```":
            i += 1
        sql = "\n".join(lines[start:i])
        kinds = {"PostgreSQL": ["pg"], "MySQL": ["my"]}.get(tab, ["my", "pg"])
        doc = table_after(i + 1)
        n += 1
        if db in SHARED and CHANGES.search(sql):
            print(f"{start}줄: 고치는 문장이라 공용 {db}에서는 돌리지 않는다. 자기 데이터베이스 이름을 준다")
            i += 1
            continue
        if SERVER.search(sql) and not OWN:
            print(f"{start}줄: 서버 전체를 바꾸는 문장이라 돌리지 않는다. 자기 컨테이너에서 OWN_SERVER=1로 돌린다")
            i += 1
            continue
        for kind in kinds:
            rows, err = run(kind, sql)
            if rows is None:
                print(f"{start}줄 {kind}: 오류 {err}")
            elif doc is None:
                print(f"{start}줄 {kind}: {max(len(rows) - 1, 0)}행 (견줄 표 없음) {rows[1:3]}")
            else:
                heads = rows and rows[0] == doc[0]
                print(f"{start}줄 {kind}: {len(rows) - 1}행, 표와 {'같다' if same(doc, rows) else '다르다 ' + str(rows)}"
                      f"{'' if heads else ' (머리칸이 다르다: ' + str(rows[0] if rows else None) + ')'}")
    i += 1
print(f"SQL 블록 {n}개")
