#!/usr/bin/env python3
"""OpenAI API helper for Omega. Credential comes from secure storage
(custom.openai) via surrogate exchange; never put a key in this file."""
import argparse
import json
import sys
import urllib.error
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

BASE = "https://api.openai.com/v1"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    request = urllib.request.Request(BASE + path, data=data)
    if data is not None:
        request.add_header("Content-Type", "application/json")
    add_surrogate_to_request(request, "custom.openai", allowed_hosts=["api.openai.com"])
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=120) as response:
            return read_json_response(response)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:800]
        raise SystemExit(f"OpenAI HTTP {exc.code}: {body}")


def main():
    parser = argparse.ArgumentParser(description="OpenAI API (Joe's account)")
    sub = parser.add_subparsers(dest="cmd", required=True)
    models = sub.add_parser("models", help="List model ids; --search filters")
    models.add_argument("--search", default="")
    chat = sub.add_parser("chat", help="Responses API call; spends Joe's API credit, only on his request")
    chat.add_argument("--model", required=True)
    chat.add_argument("--prompt", required=True)
    args = parser.parse_args()

    if args.cmd == "models":
        data = call("/models").get("data", [])
        needle = args.search.lower()
        rows = [m.get("id") for m in data if not needle or needle in (m.get("id") or "").lower()]
        print(json.dumps({"count": len(rows), "models": sorted(rows)}, indent=2))
    elif args.cmd == "chat":
        result = call("/responses", {"model": args.model, "input": args.prompt})
        text = result.get("output_text")
        if not text:
            parts = []
            for item in result.get("output", []):
                for block in item.get("content", []) or []:
                    if block.get("type") in ("output_text", "text"):
                        parts.append(block.get("text", ""))
            text = "\n".join(p for p in parts if p)
        print(json.dumps({"model": result.get("model"), "text": text,
                          "usage": result.get("usage"), "id": result.get("id")}, indent=2))


if __name__ == "__main__":
    main()
