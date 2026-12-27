#!/usr/bin/env python3
"""Lightweight two-hop retrieval client for Ergouzi public knowledge base."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

DEFAULT_ORIGIN = os.environ.get("ERGOUZI_DOCS_ORIGIN", "https://doc.ergouzi.life").rstrip("/")
USER_AGENT = "ergouzi-assistant-skill/0.1.0"
LOCALHOST_HOSTS = {"localhost", "127.0.0.1", "::1"}
PLAYBOOK_ID_RE = re.compile(r"^[a-z0-9-]+$")
TOKEN_RE = re.compile(r"[a-z0-9]+|[\u4e00-\u9fff]+")


def normalize_origin(raw: str) -> str:
    value = raw.strip()
    parsed = urllib.parse.urlsplit(value)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"Unsupported origin scheme {parsed.scheme!r}: expected https (or http for localhost)")
    if not parsed.netloc or not parsed.hostname:
        raise ValueError(f"Invalid origin URL {raw!r}: missing host")
    if parsed.username is not None or parsed.password is not None:
        raise ValueError(f"Invalid origin URL {raw!r}: credentials are not allowed")
    if parsed.query or parsed.fragment:
        raise ValueError(f"Invalid origin URL {raw!r}: query and fragment are not allowed")
    if parsed.path.rstrip("/"):
        raise ValueError(f"Invalid origin URL {raw!r}: path must be empty")
    if parsed.scheme == "http" and parsed.hostname not in LOCALHOST_HOSTS:
        raise ValueError(f"Insecure http origin {raw!r}: http is only allowed for localhost/127.0.0.1/::1")
    return f"{parsed.scheme}://{parsed.netloc}"


def fetch_json(url: str, timeout: int = 15) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_text(url: str, timeout: int = 15) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "text/markdown, text/html, text/plain;q=0.9"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8")


def extract_query_terms(q: str) -> list[str]:
    terms: list[str] = []
    seen: set[str] = set()

    def add(term: str) -> None:
        if term and term not in seen:
            seen.add(term)
            terms.append(term)

    for raw in q.replace("，", " ").replace(",", " ").split():
        add(raw)
        for match in TOKEN_RE.findall(raw):
            add(match)
            if "\u4e00" <= match[0] <= "\u9fff" and len(match) > 2:
                for i in range(len(match) - 1):
                    add(match[i : i + 2])
    return terms


def local_score(entry: dict[str, Any], query: str) -> int:
    q = query.strip().lower()
    if not q:
        return 0
    cq = q.replace(" ", "").replace("-", "").replace("_", "")
    terms = extract_query_terms(q)
    title = str(entry.get("title", "")).lower()
    summary = str(entry.get("summary", "")).lower()
    aliases = " ".join(str(a).lower() for a in entry.get("aliases", []))
    tags = " ".join(str(t).lower() for t in entry.get("tags", []))
    haystack = f"{title} {summary} {aliases} {tags}"
    c_haystack = haystack.replace(" ", "").replace("-", "").replace("_", "")

    score = 0
    if cq and cq in aliases.replace(" ", "").replace("-", "").replace("_", ""):
        score += 40
    if q in title or (cq and cq in title.replace(" ", "")):
        score += 25
    if q in summary:
        score += 12
    for term in terms:
        if term in haystack or term.replace("-", "") in c_haystack:
            score += 6
    if score > 0 and entry.get("kind") == "playbook":
        score += 4
    elif score > 0 and entry.get("kind") == "atom":
        score += 3
    return score


def cmd_search(args: argparse.Namespace) -> int:
    query = args.query.strip()
    if not query:
        raise ValueError("Search query must not be empty")
    if not 1 <= args.limit <= 15:
        raise ValueError("--limit must be between 1 and 15")

    qs = urllib.parse.urlencode({"q": query, "limit": args.limit, "type": args.type})
    api_url = f"{args.origin}/api/kb/search?{qs}"
    try:
        data = fetch_json(api_url)
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    except urllib.error.HTTPError as exc:
        if exc.code == 400:
            raise
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        pass

    # Fallback: fetch compact kb-index.json and rank locally
    index = fetch_json(f"{args.origin}/kb-index.json")
    entries = index.get("entries", [])
    if args.type != "all":
        entries = [e for e in entries if e.get("kind") == args.type]
    ranked = sorted(
        ((local_score(e, query), e) for e in entries),
        key=lambda item: item[0],
        reverse=True,
    )
    results = [{**e, "score": s} for s, e in ranked if s > 0][: args.limit]
    print(
        json.dumps(
            {
                "query": query,
                "source": "kb-index.json (fallback)",
                "corpusVersion": index.get("corpusVersion"),
                "policy": index.get("policy"),
                "results": results,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def cmd_playbook(args: argparse.Namespace) -> int:
    pb_id = args.id.strip().removesuffix(".json")
    if not PLAYBOOK_ID_RE.fullmatch(pb_id):
        raise ValueError(f"Invalid playbook ID {args.id!r}: must match ^[a-z0-9-]+$")
    data = fetch_json(f"{args.origin}/playbooks/{urllib.parse.quote(pb_id, safe='')}.json")
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


def cmd_list_playbooks(args: argparse.Namespace) -> int:
    data = fetch_json(f"{args.origin}/playbooks.json")
    summary = [
        {"id": p.get("id"), "title": p.get("title"), "intent": p.get("intent"), "aliases": p.get("aliases", [])}
        for p in data.get("playbooks", [])
    ]
    print(json.dumps({"count": len(summary), "playbooks": summary}, ensure_ascii=False, indent=2))
    return 0


def cmd_chunk(args: argparse.Namespace) -> int:
    target = args.target.strip()
    if not target:
        raise ValueError("Chunk target must not be empty")
    if "://" in target or target.startswith("//"):
        parsed = urllib.parse.urlsplit(target)
        origin_parsed = urllib.parse.urlsplit(args.origin)
        if (parsed.scheme, parsed.netloc) != (origin_parsed.scheme, origin_parsed.netloc):
            raise ValueError(f"Chunk URL origin mismatch: expected {args.origin}")
        if parsed.username is not None or parsed.password is not None:
            raise ValueError("Chunk URL must not include credentials")
        if parsed.query or parsed.fragment:
            raise ValueError("Chunk URL must not include query or fragment")
        decoded_path = urllib.parse.unquote(parsed.path)
        if (
            not parsed.path.startswith("/kb-chunks/")
            or not parsed.path.endswith(".json")
            or not decoded_path.startswith("/kb-chunks/")
            or not decoded_path.endswith(".json")
            or ".." in parsed.path.split("/")
            or ".." in decoded_path.split("/")
            or "\\" in decoded_path
            or parsed.path == "/kb-chunks/.json"
        ):
            raise ValueError(f"Invalid chunk URL path {parsed.path!r}: expected /kb-chunks/<slug>.json")
        url = f"{args.origin}{parsed.path}"
    else:
        if target == "/":
            clean = "index"
        else:
            clean = target.lstrip("/")
            if clean.startswith("kb-chunks/"):
                clean = clean[len("kb-chunks/") :]
            clean = clean.rstrip("/").removesuffix(".json")
            if not clean:
                raise ValueError(f"Invalid chunk target {args.target!r}")
            if ".." in clean.split("/") or "\\" in clean:
                raise ValueError(f"Invalid chunk target {args.target!r}: path traversal is not allowed")
            clean = clean.replace("/", "__")
        url = f"{args.origin}/kb-chunks/{urllib.parse.quote(clean, safe='')}.json"
    data = fetch_json(url)
    print(json.dumps(data, ensure_ascii=False, indent=2))
    return 0


def cmd_live_notice(args: argparse.Namespace) -> int:
    content = fetch_text(f"{args.origin}/api/cubiola-notice")
    # The endpoint labels both Markdown and HTML notices as text/markdown.
    # Match the docs renderer while preserving the original content verbatim.
    is_html = re.search(r"<!doctype\s+html|<(?:html|head|body|style|div)[\s>]", content, re.IGNORECASE)
    content_type = "text/html" if is_html else "text/markdown"
    print(json.dumps({"content": content, "content_type": content_type}, ensure_ascii=False, indent=2))
    return 0


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Ergouzi public KB two-hop retrieval client")
    parser.add_argument("--origin", default=DEFAULT_ORIGIN, help="Docs site origin URL")
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search docs, QA atoms, and playbooks")
    p_search.add_argument("query", help="Search query")
    p_search.add_argument("--limit", type=int, default=5)
    p_search.add_argument("--type", default="all", choices=["all", "playbook", "atom", "doc"])
    p_search.set_defaults(func=cmd_search)

    p_pb = sub.add_parser("playbook", help="Fetch a single executable playbook by ID")
    p_pb.add_argument("id", help="Playbook ID")
    p_pb.set_defaults(func=cmd_playbook)

    p_list = sub.add_parser("list-playbooks", help="List all available playbooks")
    p_list.set_defaults(func=cmd_list_playbooks)

    p_chunk = sub.add_parser("chunk", help="Fetch a section-chunked document JSON by slug or URL")
    p_chunk.add_argument("target", help="Document slug (e.g. /start/api-key) or full chunk URL")
    p_chunk.set_defaults(func=cmd_chunk)

    p_live = sub.add_parser("live-notice", help="Fetch live Cubiola usage notice")
    p_live.set_defaults(func=cmd_live_notice)

    args = parser.parse_args()
    try:
        args.origin = normalize_origin(args.origin)
        return args.func(args)
    except urllib.error.HTTPError as exc:
        print(
            json.dumps(
                {"error": f"HTTP {exc.code} from {args.origin}", "detail": str(exc.reason)},
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 1
    except (urllib.error.URLError, TimeoutError) as exc:
        print(
            json.dumps(
                {
                    "error": f"Unable to reach {args.origin} (offline or network blocked)",
                    "detail": str(exc),
                    "hint": "Check network connectivity or use references/playbooks-catalog.md for offline catalog.",
                },
                ensure_ascii=False,
            ),
            file=sys.stderr,
        )
        return 1
    except Exception as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
