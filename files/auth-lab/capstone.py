#!/usr/bin/env python3
"""Keycloak 스터디 31장의 설계를 실습 서버에 만들고, 여는 날의 점검표를 대 본다(26.8.4).

    python3 capstone.py saessak           # 지우고 처음부터 만든 다음 점검한다
    python3 capstone.py saessak --check   # 만들어 둔 것을 점검만 한다

realm.py, login.py와 같은 폴더에 둔다. 상대나 확장이 있어야 하는 것(LDAP, 조합, 옛 회원 DB, 사번 확인)과
14장의 farm-reset은 뺐다.
"""
import html, json, re, subprocess, sys, urllib.error
from urllib.parse import quote, unquote_plus, urlencode, urljoin
import login, realm as base

NAME = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1][0] != "-" else sys.exit(__doc__)
WEB, APP = "https://farm.saessak.example/login/oauth2/code/keycloak", "https://farm.saessak.example/app/callback"
DIARY, AI_BACK = "https://diary.example/callback", "https://assistant.example/callback"
AI, MCP = "https://assistant.example/oauth/client.json", "https://mcp.saessak.example"
ACC, ACS = "https://accounting.saessak.example/saml/metadata", "https://accounting.saessak.example/saml/acs"
OIDC, FLOW = f"/realms/{NAME}/protocol/openid-connect", "farm-stepup"

def api(method, path, body=None): return base.call(method, f"/admin/realms/{NAME}{path}", body, base.admin_token())
def client(cid): return api("GET", f"/clients?clientId={quote(cid, safe='')}")[0]
def scope(name): return next(s for s in api("GET", "/client-scopes") if s["name"] == name)
def group(path): return api("GET", f"/group-by-path{path}")["id"]
def user(name): return api("GET", f"/users?exact=true&username={name}")[0]["id"]

def realm_settings():
    api("PUT", "", {
        "registrationAllowed": True, "verifyEmail": True, "resetPasswordAllowed": True, "accessTokenLifespan": 300, "ssoSessionIdleTimeout": 1800,
        "ssoSessionMaxLifespan": 36000, "offlineSessionIdleTimeout": 2592000, "revokeRefreshToken": True, "refreshTokenMaxReuse": 1,
        "passwordPolicy": "length(15) and notContainsUsername(undefined) and notEmail(undefined)",  # 운영에는 금지 목록도(15장)
        "bruteForceProtected": True, "failureFactor": 10, "maxSecondaryAuthFailures": 100,
        "webAuthnPolicyPasswordlessPasskeysEnabled": True,  # 운영에는 webAuthnPolicyPasswordlessRpId도(16장)
        "eventsEnabled": True, "eventsExpiration": 2592000, "adminEventsEnabled": True, "adminEventsDetailsEnabled": True})

def roles_and_groups():
    farm_api, admin = (client(x)["id"] for x in ("farm-api", "realm-management"))
    for name in ("field-viewer", "field-editor", "worklog-writer", "worklog-reviewer", "all-farms-viewer"): api("POST", f"/clients/{farm_api}/roles", {"name": name})
    api("POST", "/roles", {"name": "staff", "description": "직원"})
    R = {r["name"]: r for r in api("GET", f"/clients/{farm_api}/roles") + api("GET", "/roles")}
    for role, inside in {"farm-owner": ["field-editor", "worklog-writer"], "worker": ["worklog-writer"], "operator": ["all-farms-viewer"]}.items():
        api("POST", f"/roles-by-id/{R[role]['id']}/composites", [R[x] for x in inside])
    for path in ("/farms", "/farms/east-farm", "/farms/east-farm/owners", "/farms/east-farm/workers", "/staff", "/staff/support"):
        parent, name = path.rsplit("/", 1)
        api("POST", f"/groups/{group(parent)}/children" if parent else "/groups", {"name": name})
    for path, role, who in (("/farms/east-farm/owners", "farm-owner", "minji"), ("/farms/east-farm/workers", "worker", "junho"), ("/staff/support", "operator", "sora")):
        api("DELETE", f"/users/{user(who)}/role-mappings/realm", [R[role]])  # 역할은 사람이 아니라 그룹에 붙인다
        api("POST", f"/groups/{group(path)}/role-mappings/realm", [R[role]])
        api("PUT", f"/users/{user(who)}/groups/{group(path)}")
    api("POST", f"/groups/{group('/farms')}/role-mappings/clients/{farm_api}", [R["field-viewer"]]); api("POST", f"/groups/{group('/staff')}/role-mappings/realm", [R["staff"]])
    api("POST", f"/groups/{group('/staff/support')}/role-mappings/clients/{admin}", [api("GET", f"/clients/{admin}/roles/view-users")])
    newbie = base.user("newbie", "새", "회원", ""); newbie.pop("realmRoles"); api("POST", "/users", newbie)  # 아직 농장이 없는 회원
    return R, farm_api

def scopes(R, farm_api):
    def make(name, text="", audience=None, protocol="openid-connect"):
        shown = {k: str(bool(text)).lower() for k in ("include.in.token.scope", "display.on.consent.screen")}  # 동의 화면에 쓸 말이 없으면 숨긴 스코프다
        aud = {"included.client.audience": audience, "access.token.claim": "true", "introspection.token.claim": "true"}
        api("POST", "/client-scopes", {"name": name, "protocol": protocol, "attributes": shown | {"consent.screen.text": text}, "protocolMappers": [
            {"name": "audience", "protocol": protocol, "protocolMapper": "oidc-audience-mapper", "config": aud}] if audience else []})
    make("fields.rename", "밭 이름 고치기"); make("notify.send", "알림 보내기", "farm-notify")
    make("aud-farm-api", audience="farm-api"); make("aud-mcp", audience=MCP); make("farm-people"); make("staff-only", protocol="saml")
    for name in base.FARM_SCOPES:  # 토큰을 받을 곳은 스코프가 아니라 앱마다 정한다
        for m in scope(name)["protocolMappers"]: api("DELETE", f"/client-scopes/{scope(name)['id']}/protocol-mappers/models/{m['id']}")
    hide = {"access.token.claim": "false", "introspection.token.claim": "false"}  # 이름과 이메일은 액세스 토큰에서 뺀다
    for s in (scope("profile"), scope("email")):
        for m in s["protocolMappers"]: api("PUT", f"/client-scopes/{s['id']}/protocol-mappers/models/{m['id']}", m | {"config": m["config"] | hide})
    people, write = (f"/client-scopes/{scope(n)['id']}/scope-mappings" for n in ("farm-people", "fields.write"))
    api("POST", f"{people}/realm", [R["farm-owner"], R["worker"]]); api("POST", f"{people}/clients/{farm_api}", [R["field-viewer"]])
    api("POST", f"{write}/clients/{farm_api}", [R["field-editor"], R["worklog-writer"]])  # 작업자도 작업 기록을 남긴다

def clients():
    def put(cid, name, default, optional=(), **kw):
        for old in api("GET", f"/clients?clientId={quote(cid, safe='')}"): api("DELETE", f"/clients/{old['id']}")
        off = dict.fromkeys(("publicClient", "standardFlowEnabled", "implicitFlowEnabled", "directAccessGrantsEnabled", "fullScopeAllowed"), False)
        api("POST", "/clients", off | {"clientId": cid, "name": name, "protocol": "openid-connect", "defaultClientScopes": default, "optionalClientScopes": list(optional)} | kw)
    pkce, code, key = {"pkce.code.challenge.method": "S256"}, {"standardFlowEnabled": True}, {"clientAuthenticatorType": "client-jwt"}
    ours, exchange = ["basic", "acr", "roles", "profile", "email", "farm-people", "aud-farm-api"], {"standard.token.exchange.enabled": "true"}
    put("farm-web", "새싹농장 웹", ours, base.FARM_SCOPES, **code, secret="farm-web-secret", redirectUris=[WEB], attributes=pkce | {
        "post.logout.redirect.uris": "https://farm.saessak.example/", "backchannel.logout.url": "https://farm.saessak.example/logout/connect/back-channel/keycloak"})
    put("farm-app", "새싹농장 앱", ours, base.FARM_SCOPES + ["offline_access"], **code, publicClient=True, redirectUris=[APP], attributes=pkce)
    put("tractor-terminal", "트랙터 단말기", ["basic", "aud-farm-api"], ["fields.read", "offline_access"], **key, attributes={
        "oauth2.device.authorization.grant.enabled": "true", "client.offline.session.idle.timeout": "86400", "use.jwks.string": "true",
        "jwks.string": json.dumps({"keys": []})})  # 단말기마다 공개 키를 하나씩 더하고, 잃어버린 것만 뺀다
    put("field-batch", "밭 통계 배치", ["basic", "service_account", "aud-farm-api"], ["fields.read"], **key, serviceAccountsEnabled=True)
    put("harvest-diary", "수확일지", ["basic", "aud-farm-api"], ["worklog.read", "fields.rename", "offline_access"], **code, secret="harvest-diary-secret",
        consentRequired=True, redirectUris=[DIARY], attributes=pkce | {"require.pushed.authorization.requests": "true"})
    put(AI, "AI 비서", ["basic", "aud-mcp"], ["worklog.read"], **code, publicClient=True, consentRequired=True, redirectUris=[AI_BACK],
        attributes=pkce | {"use.refresh.tokens": "false"})
    put(ACC, "회계 프로그램", ["staff-only"], protocol="saml", redirectUris=[ACS], adminUrl=ACS,
        attributes={"saml_name_id_format": "persistent", "saml_force_name_id_format": "true", "saml_idp_initiated_sso_url_name": "accounting"})
    put("farm-notify", "알림 서비스", ["basic"], secret="farm-notify-secret")
    put(MCP, "새싹농장 MCP 서버", ["basic", "aud-farm-api"], ["worklog.read"], secret="farm-mcp-secret", attributes=exchange)
    c = client("farm-api")  # 역할이 달려 있으니 지우지 않고 고친다
    for kind, s in [(k, s) for k in ("default", "optional") for s in c[f"{k}ClientScopes"]]: api("DELETE", f"/clients/{c['id']}/{kind}-client-scopes/{scope(s)['id']}")
    for kind, s in (("default", "basic"), ("optional", "notify.send")): api("PUT", f"/clients/{c['id']}/{kind}-client-scopes/{scope(s)['id']}")
    api("PUT", f"/clients/{c['id']}", {"fullScopeAllowed": False, "attributes": exchange})

def policies():
    marks = {"rotated-secret": ("farm-web", "farm-api", MCP), "keep-scope": (MCP,), "device-login": ("tractor-terminal",), "built-in-console": ("security-admin-console", "admin-cli")}
    for role, cid in [(role, cid) for role, cids in marks.items() for cid in cids]: api("POST", f"/clients/{client(cid)['id']}/roles", {"name": role})
    use, auto = lambda name, conf={}: {"executor": name, "configuration": conf}, {"auto-configure": True}
    has = lambda role, no=False: {"condition": "client-roles", "configuration": {"roles": [role], "is-negative-logic": no}}
    kinds = {"condition": "client-access-type", "configuration": {"type": ["public", "confidential"]}}
    table = {"farm-baseline": ([kinds, has("built-in-console", no=True)], [use(name, auto) for name in ("full-scope-disabled", "reject-implicit-grant", "reject-ropc-grant")]),
             "pkce-required": ([kinds, has("device-login", no=True)], [use("pkce-enforcer", auto)]),  # 단말기는 인가 코드를 쓰지 않는다
             "rotate-secret": ([has("rotated-secret")], [use("secret-rotation", {"expiration-period": 7776000, "rotated-expiration-period": 172800, "remaining-rotation-period": 864000})]),
             "keep-scope": ([has("keep-scope")], [use("downscope-assertion-grant-enforcer")])}
    api("PUT", "/client-policies/profiles", {"profiles": [{"name": n, "executors": e} for n, (_, e) in table.items()]})
    api("PUT", "/client-policies/policies", {"policies": [{"name": n, "enabled": True, "conditions": c, "profiles": [n]} for n, (c, _) in table.items()]})
    api("PUT", f"/clients/{client('admin-cli')['id']}", {"directAccessGrantsEnabled": False})

def login_flow():
    flows, LOA, no_passkey = "/authentication/flows", "conditional-level-of-authentication", {"credentials": "webauthn-passwordless"}
    rows = lambda: api("GET", f"{flows}/{FLOW}/executions")
    def put(parent, what, need, **config):
        """이름에 빈칸이 있으면 하위 흐름을, 없으면 단계를 넣는다."""
        before, step = {r["id"] for r in rows()}, " " not in what
        api("POST", f"{flows}/{quote(parent)}/executions/{'execution' if step else 'flow'}", {"provider": what} if step else {"alias": what, "type": "basic-flow"})
        row = next(r for r in rows() if r["id"] not in before)
        api("PUT", f"{flows}/{FLOW}/executions", row | {"requirement": {"R": "REQUIRED", "A": "ALTERNATIVE", "C": "CONDITIONAL"}[need]})
        if config: api("POST", f"/authentication/executions/{row['id']}/config", {"alias": f"{parent} {what}", "config": config})
    def deny(parent, text): put(parent, "deny-access-authenticator", "R", denyErrorMessage=text)
    api("POST", flows, {"alias": FLOW, "providerId": "basic-flow", "topLevel": True})
    put(FLOW, "sign in", "R"); put("sign in", "auth-cookie", "A"); put("sign in", "identity-provider-redirector", "A")
    put("sign in", "stepup organization", "A"); put("stepup organization", "find organization", "C")
    put("find organization", "conditional-user-configured", "R"); put("find organization", "organization", "A")
    put("sign in", "stepup login", "A"); put("stepup login", "level 1", "C")
    put("level 1", LOA, "R", **{"loa-condition-level": "1", "loa-max-age": "36000"}); put("level 1", "auth-username-password-form", "R")
    put("level 1", "login 2FA", "C"); put("login 2FA", "conditional-user-configured", "R"); put("login 2FA", "conditional-credential", "R", **no_passkey)
    put("login 2FA", "auth-otp-form", "A"); put("login 2FA", "auth-recovery-authn-code-form", "A")
    put("level 1", "operator without 2FA", "C"); put("operator without 2FA", "conditional-user-role", "R", condUserRole="operator")
    put("operator without 2FA", "conditional-sub-flow-executed", "R", flow_to_check="login 2FA", check_result="not-executed")
    put("operator without 2FA", "conditional-credential", "R", **no_passkey); deny("operator without 2FA", "운영 담당은 OTP나 Passkey를 먼저 등록해야 합니다.")
    put("stepup login", "level 2", "C"); put("level 2", LOA, "R", **{"loa-condition-level": "2", "loa-max-age": "0"})
    put("level 2", "with passkey", "C"); put("with passkey", "conditional-user-configured", "R"); put("with passkey", "webauthn-authenticator-passwordless", "R")
    put("level 2", "without passkey", "C"); put("without passkey", "conditional-sub-flow-executed", "R", flow_to_check="with passkey", check_result="not-executed")
    deny("without passkey", "이 일은 Passkey로 확인합니다. 계정 화면에서 먼저 등록해 주세요.")
    put(FLOW, "staff app", "C"); put("staff app", "conditional-client-scope", "R", client_scope="staff-only", negate="false")
    put("staff app", "conditional-user-role", "R", condUserRole="staff", negate="true"); deny("staff app", "이 프로그램은 직원만 쓸 수 있습니다.")
    api("PUT", "", {"browserFlow": FLOW, "attributes": api("GET", "")["attributes"] | {"acr.loa.map": json.dumps({"normal": 1, "strong": 2})}})

PKCE, RESULT = {"code_challenge": "E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM", "code_challenge_method": "S256"}, []
def line(what, got, want):
    """want는 바라는 값이거나, 나온 값을 보고 맞는지 답하는 함수다."""
    RESULT.append(bool(want(got)) if callable(want) else got == want)
    print(f"통과  {what}" if RESULT[-1] else f"걸림  {what}\n        나온 것: {got}")
def example(cid, who, want):  # 콘솔의 Evaluate가 보여 주는 본보기 토큰(9장)
    t = api("GET", f"/clients/{client(cid)['id']}/evaluate-scopes/generate-example-access-token?" + urlencode({"scope": want, "userId": user(who)}))
    return {"aud": t.get("aud"), "roles": sorted(t.get("realm_access", {}).get("roles", [])), "scope": t.get("scope", ""), "names": sorted(t)}
def post(path, cid, secret=None, **form):
    try: return 200, base.call("POST", OIDC + path, form=form | {"client_id": cid} | ({"client_secret": secret} if secret else {}))
    except urllib.error.HTTPError as e: return e.code, json.loads(e.read()).get("error_description")
def knock(cid, back, **extra):
    r, _ = login.Browser(False).send("", "GET", f"{base.BASE}{OIDC}/auth?" + urlencode({"response_type": "code", "client_id": cid, "redirect_uri": back} | extra))
    return f"{r.status} {unquote_plus(r.getheader('Location') or '')}"
def accounting(who):
    """회계 프로그램을 열고 비밀번호까지 넣었을 때 마지막으로 보이는 것."""
    b, url, form = login.Browser(False), f"{base.BASE}/realms/{NAME}/protocol/saml/clients/accounting", None
    for _ in range(8):
        if url.startswith(ACS): return "들어갔다"
        r, text = b.send("", "POST" if form else "GET", url, form)
        to, act = r.getheader("Location"), re.search(r'<form[^>]*action="([^"]+)"', text)
        if not to and r.status != 200: return f"{r.status} " + html.unescape(re.search(r'(?s)class="instruction"[^>]*>(.*?)<', text).group(1)).strip()
        if 'name="otp"' in text: return "번호를 묻는다"
        url, form = (to, None) if to else (urljoin(base.BASE, html.unescape(act.group(1))), {"username": who, "password": "1234"})
    return "로그인하지 못했다"

def check():
    web, asked = example("farm-web", "minji", "openid fields.write"), lambda got: "Missing parameter: code_challenge_method" in got
    line("민지의 웹 토큰: 받을 곳은 farm-api 하나, 역할은 농장주", (web["aud"], web["roles"]), ("farm-api", ["farm-owner"]))
    line("액세스 토큰에 이름과 이메일이 없다", web["names"], lambda got: not {"name", "email", "preferred_username"} & set(got))
    line("준호가 작업 기록을 남길 fields.write를 받는다", example("farm-web", "junho", "openid fields.write")["scope"], lambda got: "fields.write" in got)
    line("농장이 아직 없는 회원의 토큰도 farm-api로 간다", example("farm-web", "newbie", "openid")["aud"], "farm-api")
    for name, cid, to in (("AI 비서", AI, MCP), ("수확일지", "harvest-diary", "farm-api")):
        got = example(cid, "minji", "worklog.read"); line(f"{name}의 토큰: 받을 곳은 {to} 하나, 역할은 없음", (got["aud"], got["roles"]), (to, []))
    for name, cid, back in (("새싹농장 웹", "farm-web", WEB), ("새싹농장 앱", "farm-app", APP), ("AI 비서", AI, AI_BACK)):
        line(f"{name}: PKCE가 없으면 거절한다", knock(cid, back), asked)
    line("수확일지: PAR를 거치지 않으면 거절한다", knock("harvest-diary", DIARY, **PKCE), lambda got: "Pushed Authorization Request is only allowed" in got)
    line("등록하지 않은 주소로는 돌려보내지 않는다", knock("farm-app", APP + "2", **PKCE), "400 ")
    for cid, secret in (("farm-web", "farm-web-secret"), ("admin-cli", None)):
        got = post("/token", cid, secret, grant_type="password", username="minji", password="1234"); line(f"{cid}: 비밀번호를 바로 토큰으로 바꾸지 못한다", got[0], 400)
    line("휴대폰 앱의 이름으로는 기기 인증이 안 된다", post("/auth/device", "farm-app")[0], lambda got: got != 200)
    run = subprocess.run([sys.executable, login.__file__, NAME, "farm-web", "minji", "--redirect", WEB, "--quiet"], capture_output=True, text=True)
    swap = {"grant_type": "urn:ietf:params:oauth:grant-type:token-exchange", "subject_token": json.loads(run.stdout)["access_token"],
            "subject_token_type": "urn:ietf:params:oauth:token-type:access_token"}
    line("새싹농장 API가 바꿔 받는 것은 알림뿐이다", [post("/token", "farm-api", "farm-api-secret", **swap, scope=s)[0] for s in ("notify.send", "fields.write")], [200, 400])
    for who, why in (("minji", "직원이 아니다"), ("sora", "OTP가 아직 없다")):
        line(f"회계 프로그램에 {who}가 비밀번호만으로 들어가지 못한다({why})", accounting(who), lambda got: got[:3] in ("401", "번호를"))
    for c in (client("tractor-terminal"), client("harvest-diary")): api("PUT", f"/clients/{c['id']}", c)  # 정책은 저장할 때 설정을 고친다
    line("단말기의 등록을 다시 저장해도 PKCE를 요구하지 않는다", client("tractor-terminal")["attributes"].get("pkce.code.challenge.method"), None)
    dated = sorted(c["clientId"] for c in api("GET", "/clients") if c.get("attributes", {}).get("client.secret.expiration.time"))
    line("시크릿에 만료일이 붙은 것은 우리 서버뿐이다", dated, lambda got: got and set(got) <= {"farm-web", "farm-api", MCP})

if __name__ == "__main__":
    if "--check" not in sys.argv:
        if NAME in [r["realm"] for r in base.call("GET", "/admin/realms", token=base.admin_token())]: base.call("DELETE", f"/admin/realms/{NAME}", token=base.admin_token())
        base.build(NAME); scopes(*roles_and_groups()); clients(); policies(); login_flow(); realm_settings()
        print("설계를 만들었다. 점검표를 대 본다.\n")
    check(); print(f"\n{RESULT.count(True)}줄 통과, {RESULT.count(False)}줄 걸림")
