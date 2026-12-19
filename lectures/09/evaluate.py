"""Lecture 09 basic evaluation: capture real local open-quri responses and tally manual grades."""

import argparse
from collections import Counter
import json
from pathlib import Path
import time
from urllib.error import URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from uuid import uuid4

CASES = Path(__file__).with_name("evaluation_cases.json")
CHAT_URL = "http://127.0.0.1:8001/v1/chat"
FAILURES = ("検索", "根拠", "回答", "不明")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def read_jsonl(path):
    with path.open(encoding="utf-8") as source:
        return [json.loads(line) for line in source if line.strip()]


def query(question, course):
    payload = {
        "message": question,
        "request_token": str(uuid4()),
        "scope": {"type": "course", "course_slug": course},
    }
    request = Request(
        CHAT_URL,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "text/event-stream"},
        method="POST",
    )
    thread_id = None
    finished = done = False
    with build_opener(NoRedirect()).open(request, timeout=120) as response:
        if response.headers.get_content_type() != "text/event-stream":
            raise ValueError("expected an SSE response from the local demo API")
        for raw in response:
            line = raw.decode("utf-8").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].lstrip()
            if data == "[DONE]":
                done = True
                break
            event = json.loads(data)
            kind = event.get("type")
            if kind == "data-thread":
                thread_id = event["data"]["threadId"]
            elif kind == "error":
                raise ValueError("open-quri returned an error event; see the local server log")
            elif kind == "finish":
                finished = event.get("reason") == "stop"
    if not (thread_id and finished and done):
        raise ValueError("incomplete chat stream; no successful gradeable result recorded")
    return thread_id


def collect(args, cases):
    if not args.trace.is_file():
        raise ValueError("trace file not found: enable QURI_TRACE=1 and initialize the open-quri trace")
    versions = None
    with args.output.open("x", encoding="utf-8") as output:
        for i, case in enumerate(cases):
            if i:
                time.sleep(args.interval)
            thread_id = query(case["question"], args.course)
            matches = [
                row for row in read_jsonl(args.trace)
                if row.get("thread_id") == thread_id and row.get("question") == case["question"]
            ]
            if len(matches) != 1 or not str(matches[0].get("answer", "")).strip():
                raise ValueError(f"{case['id']}: exactly one matching nonempty trace is required")
            trace = matches[0]
            current_versions = trace.get("versions", {})
            index = current_versions.get("index", {})
            model = current_versions.get("model")
            if (not model or "mock" in model.lower() or not index.get("modified_at")
                    or not current_versions.get("system_prompt_sha256")):
                raise ValueError(f"{case['id']}: real model, prompt hash and material index required")
            compact = {
                "model": model,
                "system_prompt_sha256": current_versions["system_prompt_sha256"],
                "index_modified_at": index["modified_at"],
            }
            if i and versions != compact:
                raise ValueError(f"{case['id']}: model, prompt or index changed during evaluation")
            versions = compact
            row = {
                **case,
                "thread_id": thread_id,
                "versions": compact,
                "answer": trace["answer"],
                "citations": [
                    {"block_id": c["block_id"], "title": c["title"]} for c in trace.get("citations", [])
                ],
                "grade": None,
                "failure": None,
                "note": "",
            }
            output.write(json.dumps(row, ensure_ascii=False) + "\n")
            output.flush()
            print(f"{case['id']} captured; grading pending", flush=True)


def summarize(path, cases):
    rows = read_jsonl(path)
    expected = {case["id"]: case for case in cases}
    if len(rows) != len(expected) or {row.get("id") for row in rows} != set(expected):
        raise ValueError("need one recorded, graded result for each of the ten cases")
    grades, failures = Counter(), Counter()
    for row in rows:
        case = expected[row["id"]]
        if any(row.get(key) != value for key, value in case.items()) or not row.get("answer"):
            raise ValueError(f"{row['id']}: case fields or recorded answer are missing")
        grade, failure = row.get("grade"), row.get("failure")
        if grade not in ("○", "△", "×") or not str(row.get("note", "")).strip():
            raise ValueError(f"{row['id']}: enter a manual grade and note")
        if (grade == "○" and failure is not None) or (grade != "○" and failure not in FAILURES):
            raise ValueError(f"{row['id']}: inconsistent failure category")
        grades[grade] += 1
        if failure:
            failures[failure] += 1
    print(f"全{len(rows)}問: " + " / ".join(f"{g} {grades[g]}件" for g in ("○", "△", "×")))
    print("失敗分類: " + " / ".join(f"{k} {failures[k]}件" for k in FAILURES))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    run = commands.add_parser("collect", help="send real requests to the local demo API")
    run.add_argument("--trace", required=True, type=Path)
    run.add_argument("--output", required=True, type=Path)
    run.add_argument("--course", default="aie-2026")
    run.add_argument("--interval", default=32.0, type=float)
    summary = commands.add_parser("summarize", help="tally manually graded observations")
    summary.add_argument("file", type=Path)
    args = parser.parse_args()
    try:
        cases = json.loads(CASES.read_text(encoding="utf-8"))
        if args.command == "collect":
            if not args.interval >= 0 or args.interval == float("inf"):
                parser.error("--interval must be finite and nonnegative")
            collect(args, cases)
        else:
            summarize(args.file, cases)
    except (URLError, OSError, UnicodeError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Evaluation stopped: {exc}\n")


if __name__ == "__main__":
    main()
