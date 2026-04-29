#!/usr/bin/env python3
"""
Debug viewer for tau coding-agent rollouts.

Renders the per-task rollout (LLM messages, tool calls, tool results) into a
readable transcript so you can debug what the LLM saw and how it reasoned.

USAGE:
    python3 debug_rollout.py task8                         # writes debug_task8.txt
    python3 debug_rollout.py task8 task9 task10            # multiple tasks
    python3 debug_rollout.py task8 --solution Grit-Agent34_filelist
    python3 debug_rollout.py task8 --inline                # print to stdout
    python3 debug_rollout.py task8 --max 800               # truncate long blocks

Where rollouts live:
    workspace/tasks/<task>/solutions/<solution>/rollout.jsonl   # streamed events
    workspace/tasks/<task>/solutions/<solution>/solve.json      # full record
    workspace/tasks/<task>/solutions/<solution>/solution.diff   # final diff

WHAT IS / IS NOT IN THE ROLLOUT:
  • USER messages          → YES (recorded as message_start/message_end)
  • ASSISTANT messages     → YES (text content + tool calls)
  • TOOL RESULTS           → YES (toolResult role)
  • SYSTEM prompt          → NO!  Passed as an API parameter, not as a logged
                              event. To verify the v246 "Reference target
                              files (MANDATORY)" section is delivered, you
                              must dump it from inside `buildSystemPrompt`.
  • runReferenceExploit    → NO   (its dlog() output goes to stderr inside
    `dlog()` lines             docker, not into the rollout). Set
                              TAU_REFERENCE_QUIET=0 and capture stderr to see.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
WORKSPACE = ROOT / "workspace" / "tasks"


def truncate(s: str, n: int) -> str:
    if n <= 0 or len(s) <= n:
        return s
    return s[:n] + f"\n... [TRUNCATED {len(s) - n} chars] ..."


def render_content(content, max_chars: int) -> str:
    """Render assistant/user content array as plain text."""
    if not isinstance(content, list):
        return repr(content)
    out = []
    for block in content:
        btype = block.get("type", "?")
        if btype == "text":
            out.append(truncate(block.get("text", ""), max_chars))
        elif btype == "toolCall":
            args = block.get("arguments", {})
            args_repr = json.dumps(args, indent=2, ensure_ascii=False)
            out.append(
                f"[TOOL_CALL name={block.get('name')} id={block.get('id')}]\n"
                f"{truncate(args_repr, max_chars)}"
            )
        else:
            out.append(f"[{btype}] {truncate(json.dumps(block, ensure_ascii=False), max_chars)}")
    return "\n".join(out)


def render_rollout(rollout_path: Path, max_chars: int) -> str:
    lines = []
    turn = 0
    seen_message_ids: set[int] = set()

    def write(s: str) -> None:
        lines.append(s)

    write(f"=== rollout: {rollout_path}")

    with open(rollout_path) as f:
        for raw in f:
            raw = raw.strip()
            if not raw:
                continue
            try:
                ev = json.loads(raw)
            except json.JSONDecodeError:
                continue

            etype = ev.get("type")

            if etype == "session":
                write(f"\n[session] cwd={ev.get('cwd')} id={ev.get('id')[:8]}… version={ev.get('version')}")
            elif etype == "agent_start":
                write("\n[agent_start]")
            elif etype == "agent_end":
                msgs = ev.get("messages", [])
                write(f"\n[agent_end] new_messages={len(msgs)}")
            elif etype == "turn_start":
                turn += 1
                write(f"\n{'─' * 70}\n=== TURN {turn} ===")
            elif etype == "turn_end":
                tres = ev.get("toolResults") or []
                write(f"--- end of turn {turn} (tool_results={len(tres)})")
            elif etype == "message_end":
                msg = ev.get("message", {})
                role = msg.get("role", "?")
                # Skip duplicate message_end's whose content matches message_start exactly
                key = id(msg)
                if key in seen_message_ids:
                    continue
                seen_message_ids.add(key)

                if role == "user":
                    write(f"\n>> USER message:")
                    write(render_content(msg.get("content"), max_chars))
                elif role == "assistant":
                    model = msg.get("model", "?")
                    usage = msg.get("usage") or {}
                    write(
                        f"\n<< ASSISTANT (model={model} "
                        f"in={usage.get('input', 0)} out={usage.get('output', 0)} "
                        f"cache_read={usage.get('cacheRead', 0)} stop={msg.get('stopReason')}):"
                    )
                    rendered = render_content(msg.get("content"), max_chars)
                    write(rendered if rendered.strip() else "[empty content]")
                elif role == "toolResult":
                    is_err = msg.get("isError", False)
                    err_tag = " [ERROR]" if is_err else ""
                    write(f"\n>> TOOL_RESULT{err_tag} name={msg.get('toolName')} id={msg.get('toolCallId')}:")
                    write(render_content(msg.get("content"), max_chars))
            elif etype == "tool_execution_start":
                # Already covered by assistant toolCall block — skip to avoid noise
                pass
            elif etype == "tool_execution_end":
                pass
            # message_start / message_update are streaming partials → ignore
    return "\n".join(lines) + "\n"


def render_summary(solve_path: Path) -> str:
    if not solve_path.exists():
        return ""
    try:
        d = json.loads(solve_path.read_text())
    except Exception as e:
        return f"[failed to read solve.json: {e}]\n"
    r = d.get("result", {}) or {}
    summary = [
        "─" * 70,
        "SOLVE SUMMARY",
        f"  task           : {d.get('task_name')}",
        f"  solution       : {d.get('solution_name')}",
        f"  agent          : {d.get('agent')}",
        f"  commit         : {d.get('commit_sha')}",
        f"  model          : {r.get('model')}",
        f"  exit_reason    : {r.get('exit_reason')}",
        f"  success        : {r.get('success')}",
        f"  elapsed_sec    : {r.get('elapsed_seconds')}",
        f"  request_count  : {r.get('request_count')}",
        f"  tool_calls     : {r.get('tool_calls')}",
        f"  prompt_tokens  : {r.get('prompt_tokens')}",
        f"  completion_tok : {r.get('completion_tokens')}",
        f"  cached_tokens  : {r.get('cached_tokens')}",
        "",
    ]
    return "\n".join(summary)


def render_task(task: str, solution: str, max_chars: int) -> str:
    base = WORKSPACE / task / "solutions" / solution
    rollout = base / "rollout.jsonl"
    solve = base / "solve.json"
    if not rollout.exists():
        return f"[no rollout at {rollout}]\n"
    out = []
    out.append(render_summary(solve))
    out.append(render_rollout(rollout, max_chars))
    return "\n".join(out)


def main() -> int:
    ap = argparse.ArgumentParser(description="Debug viewer for tau rollouts")
    ap.add_argument("tasks", nargs="+", help="task names, e.g. task8 task9")
    ap.add_argument("--solution", default="Grit-Agent34_filelist")
    ap.add_argument("--max", type=int, default=2000, help="truncate any single block to N chars")
    ap.add_argument("--inline", action="store_true", help="print to stdout instead of writing files")
    ap.add_argument("--out-dir", default=".", help="output directory when writing files")
    args = ap.parse_args()

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    for task in args.tasks:
        text = render_task(task, args.solution, args.max)
        if args.inline:
            print(f"\n{'#' * 70}")
            print(f"# {task} / {args.solution}")
            print(f"{'#' * 70}")
            print(text)
        else:
            out_path = out_dir / f"debug_{task}_{args.solution}.txt"
            out_path.write_text(text)
            sys.stderr.write(f"wrote {out_path} ({len(text):,} bytes)\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
