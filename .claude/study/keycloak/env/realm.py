#!/usr/bin/env python3
"""실습용 Realm을 만든다. 이름을 바꾸면 여러 개를 만들어 따로 실험할 수 있다.

    python3 realm.py saessak            # 만든다(있으면 지우고 다시 만든다)
    python3 realm.py saessak --delete   # 지운다
    python3 realm.py --token            # 관리자 토큰만 출력한다(curl로 Admin API를 부를 때)

가상의 서비스 "새싹농장"
  사용자   minji(농장주), junho(작업자), sora(운영자). 비밀번호는 모두 1234
  클라이언트
    farm-web          서버에서 도는 웹 앱. secret farm-web-secret, 콜백 http://localhost:8090/*
    farm-app          휴대폰 앱. secret 없음, PKCE 필수, 콜백 saessak://callback 과 http://127.0.0.1/*
    farm-api          API 서버(토큰을 받기만 한다)
    field-batch       밤마다 도는 배치. 서비스 계정, secret field-batch-secret
    tractor-terminal  키보드 없는 트랙터 단말기. 기기 인증(Device Flow)
    harvest-diary     다른 회사가 만든 수확일지 앱. 동의 화면이 뜬다. secret harvest-diary-secret
                      역할은 받지 못하고, 고를 수 있는 스코프는 email, fields.read, worklog.read, offline_access뿐이다
  스코프   fields.read, fields.write, worklog.read (셋 다 토큰의 aud에 farm-api를 넣는다)
"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

BASE = os.environ.get("KC_BASE", "http://localhost:8180")
# Keycloak이 메일 서버를 찾는 이름. compose.yaml로 띄웠으면 그대로 둔다
MAIL_HOST = os.environ.get("MAIL_HOST", "mail")


def call(method, path, body=None, token=None, form=None):
    data, headers = None, {}
    if form is not None:
        data = urllib.parse.urlencode(form).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    elif body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=50) as r:
        text = r.read().decode()
        return json.loads(text) if text else None


_token = {"value": None, "at": 0.0}


def admin_token():
    """관리자 토큰은 1분이면 끝난다. 받은 지 30초가 지났으면 새로 받는다."""
    if time.monotonic() - _token["at"] > 30 or not _token["value"]:
        got = call("POST", "/realms/master/protocol/openid-connect/token",
                   form={"grant_type": "password", "client_id": "admin-cli", "username": "admin", "password": "admin"})
        _token.update(value=got["access_token"], at=time.monotonic())
    return _token["value"]


def user(name, last, first, role):
    return {"username": name, "enabled": True, "email": f"{name}@saessak.example", "emailVerified": True,
            "firstName": first, "lastName": last, "realmRoles": [role],
            "credentials": [{"type": "password", "value": "1234", "temporary": False}]}


def scope(name, text):
    return {"name": name, "protocol": "openid-connect", "description": text,
            "attributes": {"include.in.token.scope": "true", "display.on.consent.screen": "true", "consent.screen.text": text},
            "protocolMappers": [{"name": "farm-api audience", "protocol": "openid-connect",
                                 "protocolMapper": "oidc-audience-mapper",
                                 "config": {"included.client.audience": "farm-api", "access.token.claim": "true",
                                            "introspection.token.claim": "true"}}]}


FARM_SCOPES = ["fields.read", "fields.write", "worklog.read"]
# optionalClientScopes를 직접 적으면 기본 스코프가 자동으로 붙지 않으므로 함께 적는다
DEFAULT_SCOPES = ["web-origins", "acr", "roles", "profile", "email", "basic"]


def client(cid, name, **kw):
    base = {"clientId": cid, "name": name, "enabled": True, "protocol": "openid-connect",
            "publicClient": False, "standardFlowEnabled": True, "directAccessGrantsEnabled": False,
            "implicitFlowEnabled": False, "serviceAccountsEnabled": False,
            "defaultClientScopes": DEFAULT_SCOPES, "optionalClientScopes": FARM_SCOPES + ["offline_access", "address", "phone", "microprofile-jwt"]}
    base.update(kw)
    return base


def realm(name):
    return {
        "realm": name, "enabled": True, "displayName": "새싹농장",
        "internationalizationEnabled": True, "supportedLocales": ["ko"], "defaultLocale": "ko",
        "smtpServer": {"host": MAIL_HOST, "port": "1025", "from": "no-reply@saessak.example", "fromDisplayName": "새싹농장"},
        "roles": {"realm": [{"name": "farm-owner", "description": "농장주"}, {"name": "worker", "description": "작업자"},
                            {"name": "operator", "description": "운영자"}]},
        "clientScopes": [scope("fields.read", "밭 정보 보기"), scope("fields.write", "밭 정보 고치기"), scope("worklog.read", "작업 기록 보기")],
        "users": [user("minji", "김", "민지", "farm-owner"), user("junho", "이", "준호", "worker"), user("sora", "박", "소라", "operator")],
        "clients": [
            client("farm-web", "새싹농장 웹", secret="farm-web-secret", redirectUris=["http://localhost:8090/*"],
                   webOrigins=["+"], attributes={"post.logout.redirect.uris": "+"}),
            client("farm-app", "새싹농장 앱", publicClient=True, redirectUris=["saessak://callback", "http://127.0.0.1/*"],
                   attributes={"pkce.code.challenge.method": "S256"}),
            client("farm-api", "새싹농장 API", standardFlowEnabled=False, secret="farm-api-secret"),
            # 배치와 단말기는 밭 정보를 보기만 한다. 다른 스코프를 청하면 invalid_scope로 거절된다
            client("field-batch", "밭 통계 배치", standardFlowEnabled=False, serviceAccountsEnabled=True, secret="field-batch-secret",
                   optionalClientScopes=["fields.read"]),
            client("tractor-terminal", "트랙터 단말기", publicClient=True, standardFlowEnabled=False,
                   attributes={"oauth2.device.authorization.grant.enabled": "true"},
                   optionalClientScopes=["fields.read", "offline_access"]),
            # 다른 회사의 앱이라 역할(roles)은 주지 않고, 고칠 수 있는 스코프(fields.write)도 열어 주지 않는다
            client("harvest-diary", "수확일지", consentRequired=True, secret="harvest-diary-secret",
                   redirectUris=["http://localhost:8091/callback"],
                   defaultClientScopes=["web-origins", "acr", "profile", "basic"],
                   optionalClientScopes=["email", "fields.read", "worklog.read", "offline_access"]),
        ],
    }


def build(name):
    # Realm JSON에 clientScopes를 함께 적으면 기본 스코프(profile, email, roles 등)가 만들어지지 않는다.
    # 그래서 빈 Realm을 먼저 만들고 나머지를 하나씩 더한다.
    r = realm(name)
    scopes, clients, users = r.pop("clientScopes"), r.pop("clients"), r.pop("users")
    call("POST", "/admin/realms", r, admin_token())
    for s in scopes:
        call("POST", f"/admin/realms/{name}/client-scopes", s, admin_token())
    for c in clients:
        call("POST", f"/admin/realms/{name}/clients", c, admin_token())
    roles = {x["name"]: x for x in call("GET", f"/admin/realms/{name}/roles", token=admin_token())}
    for u in users:
        wanted = u.pop("realmRoles")
        call("POST", f"/admin/realms/{name}/users", u, admin_token())
        uid = call("GET", f"/admin/realms/{name}/users?exact=true&username={u['username']}", token=admin_token())[0]["id"]
        call("POST", f"/admin/realms/{name}/users/{uid}/role-mappings/realm", [roles[w] for w in wanted], admin_token())


if __name__ == "__main__":
    args = sys.argv[1:]
    # --help처럼 줄표로 시작하는 말이 Realm 이름이 되지 않게, 아는 것이 아니면 쓰는 법만 보여 준다
    if not args or (args[0].startswith("-") and args[0] != "--token"):
        sys.exit(__doc__)
    if args[0] == "--token":
        print(admin_token()); sys.exit()
    try:
        call("DELETE", f"/admin/realms/{args[0]}", token=admin_token())
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    if "--delete" not in args:
        build(args[0])
        print(f"만들었다: {BASE}/realms/{args[0]}/.well-known/openid-configuration")
