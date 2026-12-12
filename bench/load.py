"""Measure how many tokens each part of the Claude Code setup adds to every request.
Sends a trivial one-turn prompt with parts of the setup switched off.
Usage: python load.py [--model sonnet]
"""
import argparse, json, subprocess
from pathlib import Path
from bench import find_claude, HERE

STEPS = [
    ("full setup", []),
    ("no MCP servers", ["--strict-mcp-config"]),
    ("no skills/commands", ["--disable-slash-commands"]),
    ("no MCP + no skills", ["--strict-mcp-config", "--disable-slash-commands"]),
    ("+ no user settings", ["--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "project,local"]),
    ("+ no built-in tools", ["--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "project,local", "--tools", ""]),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="sonnet")
    a = ap.parse_args()
    claude = find_claude()
    work = HERE / "runs" / "load"
    work.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, flags in STEPS:
        cmd = [claude, "-p", "Reply with OK only.", "--output-format", "json", "--model", a.model] + flags
        p = subprocess.run(cmd, cwd=work, capture_output=True, text=True, encoding="utf-8", timeout=300)
        d = json.loads(p.stdout)
        u = d.get("usage", {})
        ctx = u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0)
        rows.append({"step": name, "context_tokens": ctx, "cost_usd": d.get("total_cost_usd", 0),
                     "ok": not d.get("is_error"), "reply": d.get("result", "")[:80]})
        print(f"{name:24} context={ctx:>7}  cost=${d.get('total_cost_usd', 0):.4f}  ok={not d.get('is_error')}", flush=True)
    (HERE / "load_results.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved load_results.json")


if __name__ == "__main__":
    main()
