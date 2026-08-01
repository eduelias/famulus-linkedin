"""One-time LinkedIn authorization (browser consent):

    LINKEDIN_CLIENT_ID=... LINKEDIN_CLIENT_SECRET=... famulus-linkedin-auth

App needs products 'Share on LinkedIn' + 'Sign In with LinkedIn using OpenID
Connect', with redirect URL http://localhost:8765/cb registered.
Writes linkedin_token.json — copy it to famulus's data/ dir. Token ~60 days.
"""
import http.server
import json
import os
import sys
import threading
import urllib.parse
import webbrowser

import httpx

REDIRECT = "http://localhost:8765/cb"
SCOPES = "openid profile w_member_social"


def main() -> None:
    cid = os.environ.get("LINKEDIN_CLIENT_ID")
    secret = os.environ.get("LINKEDIN_CLIENT_SECRET")
    if not cid or not secret:
        sys.exit("set LINKEDIN_CLIENT_ID and LINKEDIN_CLIENT_SECRET")
    out = os.environ.get("LINKEDIN_TOKEN_OUT", "linkedin_token.json")
    code_holder: dict[str, str] = {}

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            code_holder["code"] = q.get("code", [""])[0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"Done - you can close this tab.")

        def log_message(self, *a):
            pass

    server = http.server.HTTPServer(("localhost", 8765), Handler)
    threading.Thread(target=server.handle_request, daemon=True).start()

    url = ("https://www.linkedin.com/oauth/v2/authorization?response_type=code"
           f"&client_id={cid}&redirect_uri={urllib.parse.quote(REDIRECT)}"
           f"&scope={urllib.parse.quote(SCOPES)}")
    print("Opening browser for LinkedIn consent...")
    webbrowser.open(url)
    while "code" not in code_holder:
        pass

    tok = httpx.post("https://www.linkedin.com/oauth/v2/accessToken", data={
        "grant_type": "authorization_code", "code": code_holder["code"],
        "redirect_uri": REDIRECT, "client_id": cid, "client_secret": secret,
    }).json()
    if "access_token" not in tok:
        sys.exit(f"auth failed: {tok}")
    me = httpx.get("https://api.linkedin.com/v2/userinfo",
                   headers={"Authorization": f"Bearer {tok['access_token']}"}).json()
    with open(out, "w") as f:
        json.dump({"access_token": tok["access_token"], "person_id": me["sub"]}, f)
    print(f"token written to {os.path.abspath(out)} (valid ~60 days) — "
          "copy it to famulus's data/ dir")


if __name__ == "__main__":
    main()
