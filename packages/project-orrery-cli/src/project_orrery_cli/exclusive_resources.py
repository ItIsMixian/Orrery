"""Thin loopback fixture client. Deliberately no approve/human actor command.

Main CLI registration belongs to the integrator. This module is independently
invocable with python -m project_orrery_cli.exclusive_resources.
"""
from __future__ import annotations

import argparse
import http.client
import json
import sys
from pathlib import Path
from urllib.parse import urlsplit


def main(argv=None):
    parser = argparse.ArgumentParser(description="Orrery isolated exclusive-resource client (default-off server)")
    parser.add_argument("action", choices=("request", "inspect", "acquire", "apply", "transition"))
    parser.add_argument("--url", required=True, help="exact http://127.0.0.1:port")
    parser.add_argument("--session-file", required=True, help="local fixture session cookie; never printed")
    parser.add_argument("--input", help="bounded request JSON file")
    args = parser.parse_args(argv)
    url = urlsplit(args.url)
    if url.scheme != "http" or url.hostname != "127.0.0.1" or not url.port or url.path not in {"", "/"} or url.username or url.password or url.query or url.fragment:
        parser.error("exact loopback URL required")
    connection = None
    try:
        session_path = Path(args.session_file)
        if session_path.stat().st_size > 256:
            raise ValueError("session file exceeds ceiling")
        session = session_path.read_text().strip()
        if not session or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-" for c in session):
            raise ValueError("invalid session token")
        body = None
        if args.action != "inspect":
            if not args.input or Path(args.input).stat().st_size > 2 * 1024 * 1024:
                raise ValueError("bounded --input required")
            body = Path(args.input).read_bytes()
        connection = http.client.HTTPConnection("127.0.0.1", url.port, timeout=10)
        connection.request("GET" if args.action == "inspect" else "POST",
                           "/api/v1/exclusive-resources/" + args.action, body=body,
                           headers={"Origin": f"http://127.0.0.1:{url.port}", "Content-Type": "application/json",
                                    "Cookie": "orrery_exclusive_fixture=" + session})
        response = connection.getresponse()
        payload = response.read(4 * 1024 * 1024 + 1)
        if len(payload) > 4 * 1024 * 1024:
            raise ValueError("response ceiling")
        value = json.loads(payload)
        print(json.dumps(value, ensure_ascii=True))
        return 0 if response.status == 200 else 1
    except (OSError, ValueError, http.client.HTTPException):
        print(json.dumps({"error": "local fixture request failed"}))
        return 1
    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    sys.exit(main())
