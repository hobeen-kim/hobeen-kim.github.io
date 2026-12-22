#!/usr/bin/env python3
"""브라우저 대신 로그인 화면을 넘기며 Authorization Code Flow를 끝까지 밟는다. 오간 HTTP를 그대로 보여 준다.

    python3 login.py saessak farm-web minji                       # 토큰까지 받는다
    python3 login.py saessak farm-web minji --scope "openid fields.read"
    python3 login.py saessak farm-app minji --redirect saessak://callback
    python3 login.py saessak harvest-diary minji --redirect http://localhost:8091/callback   # 동의 화면까지
    python3 login.py ... --quiet        # HTTP를 숨기고 토큰 JSON만 출력한다(다른 명령에 이어 쓰기 좋다)
    python3 login.py ... --decode       # access_token, id_token을 풀어 함께 보여 준다
    python3 login.py ... --param prompt=consent --param max_age=60   # 인가 요청에 파라미터를 더한다
"""
import argparse, base64, hashlib, html, json, os, re, secrets, sys
import http.client
from http.cookies import SimpleCookie
from urllib.parse import parse_qs, urlencode, urljoin, urlsplit

SECRETS = {"farm-web": "farm-web-secret", "harvest-diary": "harvest-diary-secret",
           "field-batch": "field-batch-secret", "farm-api": "farm-api-secret"}
REDIRECTS = {"farm-web": "http://localhost:8090/login/oauth2/code/keycloak", "farm-app": "saessak://callback",
             "harvest-diary": "http://localhost:8091/callback"}
b64 = lambda b: base64.urlsafe_b64encode(b).rstrip(b"=").decode()


class Browser:
    def __init__(self, show):
        self.jar, self.show = {}, show

    def send(self, title, method, url, form=None, headers=None):
        u = urlsplit(url)
        path = u.path + (f"?{u.query}" if u.query else "")
        body = urlencode(form) if form is not None else None
        h = dict(headers or {})
        if body is not None:
            h["Content-Type"] = "application/x-www-form-urlencoded"
        if self.jar and "no-cookie" not in h:
            h["Cookie"] = "; ".join(f"{k}={v}" for k, v in self.jar.items())
        h.pop("no-cookie", None)
        c = http.client.HTTPConnection(u.netloc, timeout=30)
        c.request(method, path, body, h)
        r = c.getresponse()
        text = r.read().decode("utf-8", "replace")
        for v in r.headers.get_all("Set-Cookie") or []:
            for k, m in SimpleCookie(v).items():
                if m["max-age"] == "0":
                    self.jar.pop(k, None)
                else:
                    self.jar[k] = m.value
        if self.show:
            print(f"\n===== {title}\n{method} {path} HTTP/1.1\nHost: {u.netloc}")
            for k, v in h.items():
                print(f"{k}: {v if len(v) < 160 else v[:160] + '…'}")
            if body:
                print(f"\n{body}")
            print(f"\nHTTP/1.1 {r.status} {r.reason}")
            for k, v in r.getheaders():
                if k.lower() in ("location", "content-type", "set-cookie", "cache-control", "www-authenticate"):
                    print(f"{k}: {v if len(v) < 260 else v[:260] + '…'}")
            if "json" in (r.headers.get("Content-Type") or ""):
                print("\n" + json.dumps(json.loads(text), indent=2, ensure_ascii=False))
        return r, text


def decode(token):
    h, p, _ = token.split(".")
    pad = lambda s: json.loads(base64.urlsafe_b64decode(s + "=" * (-len(s) % 4)))
    return {"header": pad(h), "payload": pad(p)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("realm"); ap.add_argument("client"); ap.add_argument("user")
    ap.add_argument("--password", default="1234"); ap.add_argument("--scope", default="openid")
    ap.add_argument("--redirect"); ap.add_argument("--param", action="append", default=[])
    ap.add_argument("--base", default="http://localhost:8180"); ap.add_argument("--no-pkce", action="store_true")
    ap.add_argument("--stop-at-code", action="store_true"); ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--decode", action="store_true")
    a = ap.parse_args()
    b = Browser(not a.quiet)
    ep = f"{a.base}/realms/{a.realm}/protocol/openid-connect"
    redirect = a.redirect or REDIRECTS.get(a.client, "http://localhost:8090/callback")
    verifier, state, nonce = b64(os.urandom(32)), secrets.token_urlsafe(16), secrets.token_urlsafe(16)
    q = {"response_type": "code", "client_id": a.client, "redirect_uri": redirect, "scope": a.scope, "state": state}
    if "openid" in a.scope.split():
        q["nonce"] = nonce
    if not a.no_pkce:
        q |= {"code_challenge": b64(hashlib.sha256(verifier.encode()).digest()), "code_challenge_method": "S256"}
    q |= dict(p.split("=", 1) for p in a.param)
    r, text = b.send("1. 인가 요청(브라우저)", "GET", f"{ep}/auth?{urlencode(q)}")
    step = 2
    while r.status == 200:
        m = re.search(r'<form[^>]*action="([^"]+)"', text)
        if not m:
            msg = re.search(r'(?s)class="[^"]*(?:instruction|kc-feedback-text)[^"]*"[^>]*>(.*?)<', text)
            sys.exit(f"폼이 없다. 화면 문구: {html.unescape(msg.group(1)).strip() if msg else text[:400]}")
        if 'name="password"' in text:
            form, what = {"username": a.user, "password": a.password, "credentialId": ""}, "로그인"
        elif 'name="username"' in text:  # 조직이 있는 Realm은 아이디를 먼저 묻는다
            form, what = {"username": a.user}, "아이디"
        else:
            form, what = {"accept": "Yes", **dict(re.findall(r'type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"', text))}, "동의"
        r, text = b.send(f"{step}. 화면 제출({what})", "POST", urljoin(a.base, html.unescape(m.group(1))), form)
        step += 1
        if step > 6:
            sys.exit("화면이 끝나지 않는다. --quiet를 빼고 확인한다.")
    loc = r.getheader("Location") or ""
    while loc.startswith(a.base) and "code=" not in loc and "error=" not in loc:
        r, text = b.send(f"{step}. 이어지는 이동", "GET", loc); loc = r.getheader("Location") or ""; step += 1
        if r.status == 200:
            m = re.search(r'<form[^>]*action="([^"]+)"', text)
            r, text = b.send(f"{step}. 화면 제출(동의)", "POST", urljoin(a.base, html.unescape(m.group(1))), {"accept": "Yes", **dict(re.findall(r'type="hidden"[^>]*name="([^"]+)"[^>]*value="([^"]*)"', text))})
            loc = r.getheader("Location") or ""; step += 1
    back = parse_qs(urlsplit(loc).query or urlsplit(loc).fragment)
    if "code" not in back:
        sys.exit(f"코드를 받지 못했다: {r.status} {loc}")
    if a.stop_at_code:
        print(json.dumps({"code": back["code"][0], "code_verifier": verifier, "redirect_uri": redirect, "state": state, "nonce": nonce, "location": loc}, indent=2)); return
    form = {"grant_type": "authorization_code", "code": back["code"][0], "redirect_uri": redirect}
    if not a.no_pkce:
        form["code_verifier"] = verifier
    headers = {"no-cookie": "1"}
    if a.client in SECRETS:
        headers["Authorization"] = "Basic " + base64.b64encode(f"{a.client}:{SECRETS[a.client]}".encode()).decode()
    else:
        form["client_id"] = a.client
    r, text = b.send(f"{step}. 코드를 토큰으로 바꾸기(서버끼리)", "POST", f"{ep}/token", form, headers)
    tokens = json.loads(text)
    if a.quiet:
        print(json.dumps(tokens))
    if a.decode:
        for k in ("access_token", "id_token", "refresh_token"):
            if tokens.get(k, "").count(".") == 2:
                print(f"\n----- {k}\n" + json.dumps(decode(tokens[k]), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
