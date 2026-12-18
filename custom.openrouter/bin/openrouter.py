#!/usr/bin/env python3
"""OpenRouter API helper for Omega. Credential comes from secure storage
(custom.openrouter) via surrogate exchange; never put a key in this file."""
import argparse
import json
import sys
import urllib.error
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

BASE = "https://openrouter.ai/api/v1"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(BASE + path, data=data)
    if data is not None:
        request.add_header("Content-Type", "application/json")
    add_surrogate_to_request(request, "custom.openrouter", allowed_hosts=["openrouter.ai"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=60) as response:
            return read_json_response(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:500]
        raise SystemExit(f"OpenRouter HTTP {exc.code}: {body}")


def main():
    parser = argparse.ArgumentParser(description="OpenRouter API (Joe's account)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("key", help="Show API key info: label, usage, limit, free tier")
    sub.add_parser("credits", help="Show total credits purchased/used")
    models = sub.add_parser("models", help="List models (id + name); --search filters")
    models.add_argument("--search", default="")
    chat = sub.add_parser("chat", help="Chat completion; spends Joe's credits, only on his request")
    chat.add_argument("--model", required=True)
    chat.add_argument("--prompt", required=True)
    args = parser.parse_args()

    if args.cmd == "key":
        print(json.dumps(call("/auth/key"), indent=2))
    elif args.cmd == "credits":
        print(json.dumps(call("/credits"), indent=2))
    elif args.cmd == "models":
        data = call("/models").get("data", [])
        needle = args.search.lower()
        rows = [
            {"id": m.get("id"), "name": m.get("name")}
            for m in data
            if not needle or needle in (m.get("id", "") + " " + m.get("name", "")).lower()
        ]
        print(json.dumps({"count": len(rows), "models": rows}, indent=2))
    elif args.cmd == "chat":
        result = call(
            "/chat/completions",
            {"model": args.model, "messages": [{"role": "user", "content": args.prompt}]},
        )
        print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
