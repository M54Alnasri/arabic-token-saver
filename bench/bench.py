"""Token benchmark: same Claude Code task in English vs Arabic, before/after the plugin.

Usage:  python bench.py [--reps 2] [--model sonnet] [--claude PATH]
Needs Claude Code signed in (claude auth login) — uses your own account.
Each run happens in a fresh empty folder under bench/runs/ and the generated
calculator.html is kept there so you can check the result is the same quality.
"""
import argparse, glob, json, os, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
LABEL = ""
PLUGIN = HERE.parent / "plugins" / "arabic-token-saver"

PROMPTS = {
    "en": ("Build a simple calculator app as a single HTML file named calculator.html "
           "(HTML, CSS, JS). It must support +, -, ×, ÷, decimals, clear and delete. "
           "Use a {color} color theme."),
    "ar": ("اصنع برنامج آلة حاسبة بسيطة في ملف HTML واحد اسمه calculator.html "
           "(HTML وCSS وJS). يدعم الجمع والطرح والضرب والقسمة والكسور العشرية وزر المسح وزر الحذف. "
           "استخدم لون {color} للتصميم."),
}
COLORS = {"blue": {"en": "blue", "ar": "أزرق"}, "green": {"en": "green", "ar": "أخضر"}}

# (name, language, color, use_plugin)
CONDITIONS = [
    ("en_blue_before", "en", "blue", False),
    ("ar_blue_before", "ar", "blue", False),
    ("ar_green_before", "ar", "green", False),   # control: does the color alone change tokens?
    ("ar_green_after", "ar", "green", True),
]


def find_claude():
    pats = [os.path.expandvars(r"%APPDATA%\Claude\claude-code\*\*\claude.exe")]
    hits = sorted(sum((glob.glob(p) for p in pats), []), key=os.path.getmtime)
    return hits[-1] if hits else "claude"


def run_once(claude, model, name, lang, color, plugin, rep):
    name = name + LABEL
    work = HERE / "runs" / f"{name}_{rep}"
    work.mkdir(parents=True, exist_ok=True)
    prompt = PROMPTS[lang].format(color=COLORS[color][lang])
    cmd = [claude, "-p", prompt, "--output-format", "json", "--model", model,
           "--permission-mode", "acceptEdits", "--tools", "Write,Read,Edit"]
    if plugin:
        cmd += ["--plugin-dir", str(PLUGIN)]
    t0 = time.time()
    p = subprocess.run(cmd, cwd=work, capture_output=True, text=True, encoding="utf-8", timeout=900)
    data = json.loads(p.stdout)
    u = data.get("usage", {})
    row = {
        "condition": name, "rep": rep, "ok": not data.get("is_error"),
        "input": u.get("input_tokens", 0),
        "cache_write": u.get("cache_creation_input_tokens", 0),
        "cache_read": u.get("cache_read_input_tokens", 0),
        "output": u.get("output_tokens", 0),
        "thinking": (u.get("output_tokens_details") or {}).get("thinking_tokens", 0),
        "cost_usd": data.get("total_cost_usd", 0),
        "turns": data.get("num_turns", 0),
        "seconds": round(time.time() - t0, 1),
        "file_made": (work / "calculator.html").exists(),
        "reply": data.get("result", ""),
    }
    (work / "result.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=2)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--claude", default=find_claude())
    ap.add_argument("--only", nargs="*", help="condition names to run")
    ap.add_argument("--label", default="", help="suffix for this round, e.g. _v2")
    a = ap.parse_args()
    global LABEL
    LABEL = a.label
    rows = []
    for name, lang, color, plugin in CONDITIONS:
        if a.only and name not in a.only:
            continue
        for rep in range(1, a.reps + 1):
            print(f"running {name} #{rep} ...", flush=True)
            r = run_once(a.claude, a.model, name, lang, color, plugin, rep)
            print(f"  output={r['output']} input={r['input']} cache_write={r['cache_write']} "
                  f"cache_read={r['cache_read']} cost=${r['cost_usd']:.4f} ok={r['ok']}", flush=True)
            if not r["ok"]:
                print("  error:", r["reply"][:300]); sys.exit(1)
            rows.append(r)
    out = HERE / "results.json"
    old = json.loads(out.read_text(encoding="utf-8")) if out.exists() else []
    out.write_text(json.dumps(old + rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", out)


if __name__ == "__main__":
    main()
