"""famulus-linkedin: post to LinkedIn via the official 'Share on LinkedIn' API.

Posting is always gated. LinkedIn tokens last ~60 days with no self-serve
refresh — re-run `famulus-linkedin-auth` when posting fails with 401.
Token from that command -> DATA_DIR/linkedin_token.json
"""
import json
import os

import httpx
from famulus import config
from famulus.plugins import BasePlugin, spec

__version__ = "0.1.0"


def _token_path() -> str:
    return os.path.join(config.DATA_DIR, "linkedin_token.json")


def _auth() -> dict:
    if not os.path.exists(_token_path()):
        raise RuntimeError("LinkedIn not authorized yet — run famulus-linkedin-auth")
    with open(_token_path()) as f:
        return json.load(f)


def post(text: str) -> str:
    tok = _auth()
    r = httpx.post(
        "https://api.linkedin.com/v2/ugcPosts",
        headers={
            "Authorization": f"Bearer {tok['access_token']}",
            "X-Restli-Protocol-Version": "2.0.0",
        },
        json={
            "author": f"urn:li:person:{tok['person_id']}",
            "lifecycleState": "PUBLISHED",
            "specificContent": {
                "com.linkedin.ugc.ShareContent": {
                    "shareCommentary": {"text": text},
                    "shareMediaCategory": "NONE",
                }
            },
            "visibility": {"com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"},
        },
        timeout=30,
    )
    r.raise_for_status()
    return f"published ({r.json().get('id', 'ok')})"


class LinkedInPlugin(BasePlugin):
    name = "linkedin"
    tools = [
        spec("linkedin_post",
             "Publish a public LinkedIn post as the owner. GATED: owner must confirm.",
             {"text": {"type": "string"}}, ["text"]),
    ]
    gated = {"linkedin_post"}

    def describe(self, tool: str, args: dict) -> str:
        return f"Publish LinkedIn post:\n---\n{args.get('text', '')[:1500]}"

    def execute(self, tool: str, args: dict) -> object:
        if tool == "linkedin_post":
            return post(args["text"])
        raise ValueError(f"unknown tool {tool}")
