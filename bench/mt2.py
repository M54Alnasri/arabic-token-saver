"""Round 2 multi-turn coding: build something, then ask for 3 changes. Measures whole-conversation tokens
and judges whether the user ends up with a working program.
Usage: python mt2.py run <label> <model> <variants>    |    python mt2.py judge <label>
"""
import json, random, re, sys
from concurrent.futures import ThreadPoolExecutor
import lab
from variants import VARIANTS
from multiturn import convo

CONVOS = [
    ["اصنع لعبة الثعبان بـ HTML5 Canvas وجافاسكربت في ملف واحد",
     "خل السرعة تزيد كل 5 نقاط",
     "غيّر الألوان لثيم داكن",
     "أضف أعلى نتيجة تنحفظ في localStorage وتظهر فوق اللعبة"],
    ["سوي تطبيق قائمة مهام بجافاسكربت في ملف HTML واحد يحفظ في localStorage",
     "أضف تصنيفات للمهام (عمل، شخصي، دراسة)",
     "أضف مربع بحث يفلتر المهام",
     "خل الواجهة عربية بالكامل ومن اليمين لليسار"],
]
R = lab.HERE / "results"
JUDGE_SYS = ("You are a strict senior engineer. You see a whole conversation where an Arabic-speaking user asks an AI to build "
             "a program and then change it. Judge only the outcome for the user: by the end, can they assemble and run a correct "
             "program with every requested feature, and was it easy for them to apply each change? Length is not a virtue.")


def run(label, model, variants):
    jobs = [(v, i) for v in variants for i in range(len(CONVOS))]

    def one(job):
        v, i = job
        system = lab.CHAT_SYSTEM + ("\n\n" + VARIANTS[v] if VARIANTS[v] else "")
        r = convo(CONVOS[i], model, system, f"mt2:{label}:{v}", [])
        r.update(variant=v, convo=i, model=model)
        return r

    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(one, jobs))
    p = R / f"mt2_{label}.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    p.write_text(json.dumps(old + rows, ensure_ascii=False, indent=1), encoding="utf-8")
    for v in variants:
        rs = [r for r in rows if r["variant"] == v]
        print(f"{v:16} avg_input={sum(r['in'] for r in rs)/len(rs):8.0f} avg_output={sum(r['out'] for r in rs)/len(rs):7.0f}")
    print(f"spent ${lab.spent():.2f}")


def render(turns, texts):
    return "\n\n".join(f"--- USER ---\n{u}\n--- ASSISTANT ---\n{t}" for u, t in zip(turns, texts))


def judge(label, base="v0_base"):
    rows = json.loads((R / f"mt2_{label}.json").read_text(encoding="utf-8"))
    bases = {r["convo"]: r for r in rows if r["variant"] == base}
    jobs = [r for r in rows if r["variant"] != base]

    def one(r):
        flip = random.random() < 0.5
        c, b = render(CONVOS[r["convo"]], r["texts"]), render(CONVOS[r["convo"]], bases[r["convo"]]["texts"])
        a, bb = (c, b) if flip else (b, c)
        prompt = (f"=== Conversation A ===\n{a}\n\n=== Conversation B ===\n{bb}\n\nScore each 1-10 for the user's outcome. "
                  'Return ONLY JSON: {"A": <int>, "B": <int>, "A_issues": "<short>", "B_issues": "<short>"}')
        j = lab.call(prompt, model="opus", system=JUDGE_SYS, tag=f"mt2judge:{label}")
        d = json.loads(re.search(r"\{.*\}", j["text"], re.S).group(0))
        cs, bs = (d["A"], d["B"]) if flip else (d["B"], d["A"])
        return {"variant": r["variant"], "convo": r["convo"], "out": r["out"], "base_out": bases[r["convo"]]["out"],
                "in": r["in"], "base_in": bases[r["convo"]]["in"], "cand": cs, "base": bs,
                "issues": d.get("A_issues" if flip else "B_issues", "")}

    with ThreadPoolExecutor(4) as ex:
        res = list(ex.map(one, jobs))
    (R / f"mt2judge_{label}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    for v in sorted({r["variant"] for r in res}):
        ds = [d for d in res if d["variant"] == v]
        so = sum(d["out"] for d in ds) / sum(d["base_out"] for d in ds) - 1
        si = sum(d["in"] for d in ds) / sum(d["base_in"] for d in ds) - 1
        print(f"[{label}] {v:16} output {so*100:+6.1f}%  input {si*100:+6.1f}%  quality {sum(d['cand'] for d in ds)/len(ds):.2f} vs {sum(d['base'] for d in ds)/len(ds):.2f}")
    print(f"spent ${lab.spent():.2f}")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], sys.argv[3], sys.argv[4].split(","))
    else:
        judge(sys.argv[2])
