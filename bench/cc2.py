"""Round 2 Claude Code builds: the agent writes real files; we measure tokens and judge the produced files.
Usage: python cc2.py run <label> <model> <variants>   |   python cc2.py judge <label>
"""
import json, random, re, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import lab
from variants import VARIANTS

TASKS = [
    "سوي صفحة هبوط لمطعم برجر في ملف index.html واحد: هيدر، قائمة طعام بأسعار، قسم تواصل، وتصميم متجاوب",
    "اصنع تطبيق قائمة مهام في ملف index.html يحفظ في localStorage مع تعديل وحذف وتصفية المنجز",
    "اصنع لعبة بطاقات الذاكرة بـ 16 بطاقة في ملف index.html مع مؤقت وعدد محاولات وزر إعادة",
]
R = lab.HERE / "results"
JUDGE_SYS = ("You are a strict senior front-end engineer. Compare two single-file web apps built for an Arabic-speaking user's "
             "request. Mentally run them: correctness, bugs, every requested feature, usability and design. Size is not a virtue.")


def run(label, model, variants, reps=1):
    jobs = [(v, i, k) for v in variants for i in range(len(TASKS)) for k in range(reps)]

    def one(job):
        v, i, k = job
        cwd = lab.HERE / "runs" / f"cc2_{label}_{v}_{i}_{k}"
        r = lab.call(TASKS[i], model=model, mode="code", system=VARIANTS[v] or None, cwd=cwd, tag=f"cc2:{label}:{v}")
        f = cwd / "index.html"
        r.update(variant=v, task=i, rep=k, model=model, file=str(f), file_bytes=f.stat().st_size if f.exists() else 0)
        return r

    with ThreadPoolExecutor(3) as ex:
        rows = list(ex.map(one, jobs))
    p = R / f"cc2_{label}.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    p.write_text(json.dumps(old + rows, ensure_ascii=False, indent=1), encoding="utf-8")
    for v in variants:
        rs = [r for r in rows if r["variant"] == v]
        print(f"{v:16} avg_output={sum(r['out'] for r in rs)/len(rs):7.0f} avg_cost=${sum(r['cost'] for r in rs)/len(rs):.3f} files_ok={sum(1 for r in rs if r['file_bytes'])}/{len(rs)}")
    print(f"spent ${lab.spent():.2f}")


def judge(label, base="v0_base"):
    rows = json.loads((R / f"cc2_{label}.json").read_text(encoding="utf-8"))
    bases = {r["task"]: r for r in rows if r["variant"] == base and r["rep"] == 0}
    jobs = [r for r in rows if r["variant"] != base]

    def one(r):
        rd = lambda x: Path(x["file"]).read_text(encoding="utf-8") if x["file_bytes"] else "(no file produced)"
        flip = random.random() < 0.5
        c, b = rd(r), rd(bases[r["task"]])
        a, bb = (c, b) if flip else (b, c)
        prompt = (f"Request: {TASKS[r['task']]}\n\n=== App A (index.html) ===\n{a}\n\n=== App B (index.html) ===\n{bb}\n\n"
                  'Score each 1-10. Return ONLY JSON: {"A": <int>, "B": <int>, "A_issues": "<short>", "B_issues": "<short>"}')
        j = lab.call(prompt, model="opus", system=JUDGE_SYS, tag=f"cc2judge:{label}")
        d = json.loads(re.search(r"\{.*\}", j["text"], re.S).group(0))
        cs, bs = (d["A"], d["B"]) if flip else (d["B"], d["A"])
        return {"variant": r["variant"], "task": r["task"], "out": r["out"], "base_out": bases[r["task"]]["out"],
                "cand": cs, "base": bs, "issues": d.get("A_issues" if flip else "B_issues", "")}

    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, jobs))
    (R / f"cc2judge_{label}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for v in sorted({r["variant"] for r in res}):
        ds = [d for d in res if d["variant"] == v]
        so = sum(d["out"] for d in ds) / sum(d["base_out"] for d in ds) - 1
        print(f"[{label}] {v:16} output {so*100:+6.1f}%  quality {sum(d['cand'] for d in ds)/len(ds):.2f} vs {sum(d['base'] for d in ds)/len(ds):.2f}")
    print(f"spent ${lab.spent():.2f}")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3], sys.argv[4].split(","))
    else:
        judge(sys.argv[2])
