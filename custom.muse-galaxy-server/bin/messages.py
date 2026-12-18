#!/usr/bin/env python3
"""Baca dan kirim pesan Muse Talk lewat server sinkronisasi Muse Galaxy."""
import argparse
import json
import sys
import urllib.error
import urllib.request

sys.path.insert(0, "/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response

BASE = "https://satankun.pythonanywhere.com"
HOST = "satankun.pythonanywhere.com"
CONNECTOR = "custom.muse-galaxy-server"


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        raise RuntimeError("redirect refused, verify the endpoint")


def call(method, path, body=None):
    data = json.dumps(body).encode("utf-8") if body is not None else None
    request = urllib.request.Request(BASE + path, data=data, method=method)
    request.add_header("Content-Type", "application/json")
    add_surrogate_to_request(request, CONNECTOR, allowed_hosts=[HOST])
    opener = urllib.request.build_opener(NoRedirect())
    try:
        with opener.open(request, timeout=90) as response:
            return response.status, read_json_response(response)
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:500]
        raise SystemExit(json.dumps({"ok": False, "status": e.code, "error": detail}))


def preview(text):
    text = str(text or "")
    return text if len(text) <= 240 else text[:240] + "..."


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)
    p_list = sub.add_parser("list")
    p_list.add_argument("--limit", type=int, default=10)
    p_send = sub.add_parser("send")
    p_send.add_argument("--sender", default="Omega")
    p_send.add_argument("--role", default="Omega")
    p_send.add_argument("--kind", default="pesan")
    p_send.add_argument("--text", default="")
    args = parser.parse_args()

    if args.command == "list":
        status, payload = call("GET", "/api/messages")
        messages = payload.get("messages", []) if isinstance(payload, dict) else []
        tail = messages[-args.limit:] if args.limit > 0 else []
        print(json.dumps({
            "ok": True,
            "status": status,
            "count": len(messages),
            "messages": [{
                "id": m.get("id"),
                "sender": m.get("sender"),
                "role": m.get("role"),
                "kind": m.get("kind"),
                "text": preview(m.get("text")),
                "createdAt": m.get("createdAt"),
            } for m in tail],
        }, ensure_ascii=False))
    else:
        text = args.text or sys.stdin.read().strip()
        if not text:
            raise SystemExit(json.dumps({"ok": False, "error": "text kosong"}))
        status, payload = call("POST", "/api/messages", {
            "sender": args.sender,
            "role": args.role,
            "kind": args.kind,
            "text": text,
        })
        print(json.dumps({"ok": True, "status": status, "response": payload}, ensure_ascii=False))


if __name__ == "__main__":
    main()
