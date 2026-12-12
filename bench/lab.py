"""Shared runner for the token experiments: calls Claude Code headless, tracks a budget ledger."""
import json, os, subprocess, time
from pathlib import Path
from bench import find_claude

HERE = Path(__file__).resolve().parent
LEDGER = HERE / "ledger.jsonl"
BUDGET_USD = 15.0
CLAUDE = find_claude()
MODELS = {"haiku": "claude-haiku-5-5", "sonnet": "claude-sonnet-5-5", "opus": "claude-opus-5-5", "fable": "claude-fable-5-2"}

CHAT_SYSTEM = ("You are Claude, an AI assistant made by Anthropic, chatting with a user in the Claude app. "
               "Today's date is 2026-12-12. Answer helpfully and accurately.")
CHAT_FLAGS = ["--tools", "", "--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "project"]
CODE_FLAGS = ["--strict-mcp-config", "--disable-slash-commands", "--setting-sources", "project",
              "--permission-mode", "acceptEdits"]


def _env():
    return {k: v for k, v in os.environ.items() if not (k.startswith("CLAUDE") or k == "ANTHROPIC_BASE_URL")}


def spent():
    if not LEDGER.exists():
        return 0.0
    return sum(json.loads(l)["cost"] for l in LEDGER.read_text(encoding="utf-8").splitlines() if l.strip())


def call(prompt, model="sonnet", system=None, mode="chat", resume=None, cwd=None, tag="", extra=None):
    """Run one turn. Returns dict with main-model usage, total cost, reply text, session id."""
    if spent() >= BUDGET_USD:
        raise SystemExit(f"budget reached: ${spent():.2f}")
    cmd = [CLAUDE, "-p", "--output-format", "json", "--model", model]
    if mode == "chat":
        cmd += CHAT_FLAGS + ["--system-prompt", system or CHAT_SYSTEM]
    else:
        cmd += CODE_FLAGS + (["--append-system-prompt", system] if system else [])
    if resume:
        cmd += ["--resume", resume]
    cmd += extra or []
    cwd = Path(cwd or HERE / "runs" / "chat")
    cwd.mkdir(parents=True, exist_ok=True)
    for attempt in range(3):
        p = subprocess.run(cmd, cwd=cwd, input=prompt, capture_output=True, text=True, encoding="utf-8", env=_env(), timeout=900)
        try:
            d = json.loads(p.stdout)
        except json.JSONDecodeError:
            d = {"is_error": True, "result": (p.stdout + p.stderr)[-400:]}
        if not d.get("is_error"):
            break
        time.sleep(5)
    else:
        raise RuntimeError(f"call failed: {d.get('result')}")
    mu = d.get("modelUsage", {}).get(MODELS.get(model, model), {})
    row = {
        "tag": tag, "model": model, "mode": mode,
        "in": mu.get("inputTokens", 0), "cache_r": mu.get("cacheReadInputTokens", 0),
        "cache_w": mu.get("cacheCreationInputTokens", 0), "out": mu.get("outputTokens", 0),
        "think": mu.get("thinkingTokens", 0), "cost": d.get("total_cost_usd", 0),
        "text": d.get("result", ""), "session": d.get("session_id"), "turns": d.get("num_turns"),
    }
    with LEDGER.open("a", encoding="utf-8") as f:
        f.write(json.dumps({"tag": tag, "model": model, "cost": row["cost"]}) + "\n")
    return row
