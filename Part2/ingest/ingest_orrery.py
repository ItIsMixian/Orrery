"""Build the small Orrery data lake from local sources.

Zones produced (under ../lake):
  raw_sanitized/  - per-record extracts with private content removed (no prompts, answers, code, emails)
  curated/        - cleaned, typed tables ready to join with the relational schema
  lake_manifest.csv - one row per lake object; loads into the lake_object table

The landing zone (raw harness transcripts, the Git repository itself) is read in place
and never copied: raw transcripts must not leave the machine.

Usage: python -I ingest_orrery.py <orrery_repo> <claude_project_log_dir>
"""
import csv
import hashlib
import json
import re
import subprocess
import sys
import uuid
from collections import Counter, defaultdict
from pathlib import Path

LAKE = Path(__file__).resolve().parent.parent / "lake"
AZURE_PREFIX = "abfss://orrery-lake@<storage-account>.dfs.core.windows.net"
NS = uuid.UUID("6f0e5a1c-3c1b-4c55-9d43-0a7e2f1b9b10")  # namespace for deterministic object ids


def write_csv(rel_path, header, rows):
    path = LAKE / rel_path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return path


def sha256_file(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------- harness usage
def ingest_claude_usage(log_dir):
    """Aggregate token/tool usage per Claude Code session. Reads only usage metadata."""
    rows = []
    for f in sorted(Path(log_dir).glob("*.jsonl")):
        usage_by_msg, models, tools = {}, Counter(), Counter()
        tool_ids, first_ts, last_ts, user_turns = set(), None, None, 0
        with f.open(encoding="utf-8", errors="replace") as fh:
            for line in fh:
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                ts = ev.get("timestamp")
                if ts:
                    first_ts = ts if first_ts is None or ts < first_ts else first_ts
                    last_ts = ts if last_ts is None or ts > last_ts else last_ts
                if ev.get("type") == "user" and isinstance(ev.get("message", {}).get("content"), str):
                    user_turns += 1          # counted only; text is never read into output
                msg = ev.get("message") or {}
                if ev.get("type") != "assistant" or not isinstance(msg, dict):
                    continue
                mid = msg.get("id")
                if mid and isinstance(msg.get("usage"), dict):
                    usage_by_msg[mid] = msg["usage"]   # streamed blocks repeat the same usage
                    models[msg.get("model", "unknown")] += 1
                for block in msg.get("content") or []:
                    if isinstance(block, dict) and block.get("type") == "tool_use":
                        if block.get("id") not in tool_ids:
                            tool_ids.add(block.get("id"))
                            tools[block.get("name", "unknown")] += 1
        if not usage_by_msg:
            continue
        tot = defaultdict(int)
        for u in usage_by_msg.values():
            for k in ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens"):
                v = u.get(k)
                if isinstance(v, int):
                    tot[k] += v
        rows.append([
            hashlib.sha256(f.stem.encode()).hexdigest()[:16],   # pseudonymous session key
            first_ts, last_ts, user_turns, len(usage_by_msg),
            ";".join(sorted(m for m in models if m != "<synthetic>")),
            tot["input_tokens"], tot["cache_creation_input_tokens"],
            tot["cache_read_input_tokens"], tot["output_tokens"],
            sum(tools.values()), json.dumps(dict(tools.most_common(8)), ensure_ascii=False),
            "local_observation",
        ])
    return write_csv("raw_sanitized/harness_usage/claude_sessions.csv",
                     ["session_key", "first_event_at", "last_event_at", "user_turns", "model_calls",
                      "models", "input_tokens", "cache_creation_tokens", "cache_read_tokens",
                      "output_tokens", "tool_calls", "top_tools", "source_class"], rows), len(rows)


# ---------------------------------------------------------------- git history
DOC_RE = re.compile(r"^(docs/|AGENTS\.md|README)")
TEST_RE = re.compile(r"^tests?/|/tests?/|_test\.|test_")


def ingest_git(repo):
    """One `git log` call (each git spawn costs memory on this machine)."""
    out = subprocess.run(
        ["git", "-C", str(repo), "log", "--no-merges", "--date=iso-strict",
         "--pretty=format:@@%H|%cI|%s", "--numstat"],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
        stdin=subprocess.DEVNULL).stdout
    rows, cur = [], None

    def flush():
        if cur:
            rows.append([cur["sha"], cur["at"], cur["type"], cur["files"], cur["add"], cur["del"],
                         cur["docs"], cur["tests"], cur["files"] - cur["docs"] - cur["tests"]])

    for line in out.splitlines():
        if line.startswith("@@"):
            flush()
            sha, at, subject = line[2:].split("|", 2)
            m = re.match(r"^(\w+)(\(.+?\))?!?:", subject)
            cur = {"sha": sha, "at": at, "type": m.group(1).lower() if m else "other",
                   "files": 0, "add": 0, "del": 0, "docs": 0, "tests": 0}
        elif line.strip() and cur is not None:
            parts = line.split("\t")
            if len(parts) != 3:
                continue
            a, d, p = parts
            cur["files"] += 1
            cur["add"] += int(a) if a.isdigit() else 0
            cur["del"] += int(d) if d.isdigit() else 0
            if DOC_RE.search(p):
                cur["docs"] += 1
            elif TEST_RE.search(p):
                cur["tests"] += 1
    flush()
    return write_csv("curated/git/commits.csv",
                     ["commit_sha", "committed_at", "change_type", "files_changed", "lines_added",
                      "lines_removed", "doc_files", "test_files", "code_files"], rows), len(rows)


# ---------------------------------------------------------------- authority documents
LIFECYCLE = ("accepted", "approved", "proposed", "draft", "rejected", "superseded",
             "deprecated", "withdrawn", "changes requested", "completed", "active",
             "pending", "validated", "candidate", "blocked")


def normalise_status(raw):
    """Map a free-text status to a controlled vocabulary.

    Older documents carry commentary after the state word ("Accepted - <reviewer
    note>"). The vocabulary keeps the state; the commentary is document content
    and is not emitted. qualified records that commentary was present, so the
    data-quality signal survives without the text.
    """
    if not raw:
        return "unknown", "false"
    low = raw.strip().lower()
    for term in LIFECYCLE:
        if low.startswith(term):
            return term.replace(" ", "_"), ("true" if len(low) > len(term) + 1 else "false")
    for term in LIFECYCLE:
        if term in low:
            return term.replace(" ", "_"), "true"
    return "other", "true"


def ingest_docs(repo):
    rows = []
    groups = [("ADR", "docs/decisions/[0-9]*.md"), ("Plan", "docs/implementation/plans/*.md"),
              ("Design", "docs/design/*.md"), ("Validation", "docs/validation/*.md")]
    for doc_type, pattern in groups:
        for p in sorted(Path(repo).glob(pattern)):
            if p.name.startswith("0000-template"):
                continue
            head = p.read_text(encoding="utf-8", errors="replace")[:3000]
            # Titles are read but not emitted: they are document content, and the
            # inventory only needs type, location, lifecycle state and size.
            status = re.search(r"^(?:Status|状态)\s*[:：]\s*(.+)$", head, re.M)
            date = re.search(r"^(?:Date|日期)\s*[:：]\s*(\d{4}-\d{2}-\d{2})", head, re.M) \
                or re.match(r"(\d{4}-\d{2}-\d{2})", p.name)
            state, qualified = normalise_status(status.group(1) if status else None)
            rows.append([doc_type, p.relative_to(repo).as_posix(), state, qualified,
                         date.group(1) if date else "unknown",
                         p.stat().st_size, hashlib.sha256(p.read_bytes()).hexdigest(),
                         f"{AZURE_PREFIX}/curated/docs/body/{p.relative_to(repo).as_posix()}"])
    return write_csv("curated/docs/document_inventory.csv",
                     ["doc_type", "path", "status", "status_qualified", "doc_date",
                      "byte_size", "content_hash", "planned_body_uri"], rows), len(rows)


# ---------------------------------------------------------------- manifest
def write_manifest(paths):
    rows = []
    for p in paths:
        rel = p.relative_to(LAKE).as_posix()
        zone = rel.split("/", 1)[0]
        rows.append([str(uuid.uuid5(NS, rel)), f"{AZURE_PREFIX}/{rel}", zone, "text/csv",
                     sha256_file(p), p.stat().st_size, "true"])
    return write_csv("lake_manifest.csv",
                     ["object_id", "storage_uri", "zone", "media_type", "content_hash", "byte_size",
                      "sanitized"], rows)


if __name__ == "__main__":
    repo, logs = Path(sys.argv[1]), Path(sys.argv[2])
    outputs = []
    for fn, arg in ((ingest_claude_usage, logs), (ingest_git, repo), (ingest_docs, repo)):
        path, n = fn(arg)
        outputs.append(path)
        print(f"{path.relative_to(LAKE).as_posix()}: {n} rows")
    print("manifest:", write_manifest(outputs).relative_to(LAKE).as_posix())
