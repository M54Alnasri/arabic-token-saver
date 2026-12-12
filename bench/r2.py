"""Round 2: coding-focused chat tests (websites, apps, games), run + blind judge.
Usage:
  python r2.py run   <label> <model> <variants> [--only-prompts 0,1,2]
  python r2.py judge <label> [--only v1,v2] [--judge opus]
  python r2.py table <label,label,...>
"""
import argparse, json, random, re
from concurrent.futures import ThreadPoolExecutor
import lab
from variants import VARIANTS

PROMPTS = [
    "سوي لي صفحة هبوط (landing page) لتطبيق توصيل قهوة، فيها هيدر وقسم مميزات وأسعار وفوتر، HTML وCSS بملف واحد",
    "ابي تطبيق قائمة مهام بجافاسكربت يحفظ المهام في localStorage ويقدر يعدل ويحذف ويعلّم المنجز",
    "اصنع لعبة الثعبان (Snake) بـ HTML5 Canvas وجافاسكربت في ملف واحد مع عداد نقاط وزر إعادة",
    "اكتب API بسيط بـ Flask فيه عمليات CRUD للمنتجات مع تخزين في SQLite",
    "عندي هذا الكود في React وما يتحدث العداد لما أضغط الزر، وش المشكلة؟\n```jsx\nfunction Counter(){ let count = 0; return <button onClick={() => count++}>{count}</button> }\n```",
    "كيف أسوي تسجيل دخول بـ Firebase في تطبيق Flutter؟ اعطني الخطوات والكود",
    "سوي لعبة إكس أو (tic-tac-toe) ضد الكمبيوتر بجافاسكربت، والكمبيوتر يكون ذكي",
    "ابي سكربت بايثون ينزل كل الصور من صفحة ويب ويحفظها في مجلد",
    "اشرح لي وش الفرق بين SQL و NoSQL ومتى أستخدم كل واحد لتطبيق جوال",
    "اكتب لي متتبع مصاريف بسيط بـ React مع رسم بياني للمصاريف حسب الفئة",
    "صفحة تسجيل حساب جديد فيها تحقق من الإيميل وقوة كلمة المرور، بدون مكتبات",
    "لعبة بطاقات الذاكرة (memory game) بـ 16 بطاقة، مع مؤقت وعدد المحاولات",
]

JUDGE_SYS = ("You are a strict senior engineer evaluating AI answers to Arabic-speaking users' coding requests. "
             "Length is NOT a virtue: do not reward padding, recaps or repetition, and do not punish brevity unless "
             "something the user needed is missing. Mentally run the code: judge correctness, bugs, completeness of the "
             "requested features, robustness, usability of the result, and whether explanations needed by the user are present.")
TEMPLATE = """User request (Arabic):
{q}

=== Answer A ===
{a}

=== Answer B ===
{b}

Score each answer 1-10 for overall quality to this user. Note real bugs or missing requested features.
Return ONLY JSON: {{"A": <int>, "B": <int>, "A_issues": "<short>", "B_issues": "<short>"}}"""

R = lab.HERE / "results"


def run(label, model, variants, only=None, workers=5):
    idx = only or list(range(len(PROMPTS)))
    jobs = [(v, i) for v in variants for i in idx]

    def one(job):
        v, i = job
        system = lab.CHAT_SYSTEM + ("\n\n" + VARIANTS[v] if VARIANTS[v] else "")
        r = lab.call(PROMPTS[i], model=model, system=system, tag=f"r2:{label}:{v}")
        r.update(variant=v, prompt=i, model=model)
        return r

    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(one, jobs))
    path = R / f"r2_{label}.json"
    old = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    path.write_text(json.dumps(old + rows, ensure_ascii=False, indent=1), encoding="utf-8")
    by = {}
    for r in rows:
        by.setdefault(r["variant"], []).append(r["out"])
    for v, xs in by.items():
        print(f"{v:16} n={len(xs):3} avg_output={sum(xs)/len(xs):7.0f}")
    print(f"spent ${lab.spent():.2f}")


def judge(label, only=None, model="opus", base="v0_base"):
    rows = json.loads((R / f"r2_{label}.json").read_text(encoding="utf-8"))
    bases = {r["prompt"]: r for r in rows if r["variant"] == base}
    done_path = R / f"r2judge_{label}.json"
    done = json.loads(done_path.read_text(encoding="utf-8")) if done_path.exists() else []
    seen = {(d["variant"], d["prompt"]) for d in done}
    jobs = [r for r in rows if r["variant"] != base and r["prompt"] in bases
            and (not only or r["variant"] in only) and (r["variant"], r["prompt"]) not in seen]

    def one(r):
        flip = random.random() < 0.5
        b0 = bases[r["prompt"]]["text"]
        a, b = (r["text"], b0) if flip else (b0, r["text"])
        j = lab.call(TEMPLATE.format(q=PROMPTS[r["prompt"]], a=a, b=b), model=model, system=JUDGE_SYS, tag=f"r2judge:{label}")
        try:
            d = json.loads(re.search(r"\{.*\}", j["text"], re.S).group(0))
            cs, bs = (d["A"], d["B"]) if flip else (d["B"], d["A"])
            iss = d.get("A_issues" if flip else "B_issues", "")
        except Exception:
            return None
        if not (isinstance(cs, int) and isinstance(bs, int)):
            return None
        return {"variant": r["variant"], "prompt": r["prompt"], "out": r["out"], "base_out": bases[r["prompt"]]["out"],
                "cand": cs, "base": bs, "issues": iss}

    with ThreadPoolExecutor(5) as ex:
        res = [x for x in ex.map(one, jobs) if x]
    done += res
    done_path.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
    table([label])


def table(labels):
    for label in labels:
        p = R / f"r2judge_{label}.json"
        if not p.exists():
            continue
        done = json.loads(p.read_text(encoding="utf-8"))
        by = {}
        for d in done:
            by.setdefault(d["variant"], []).append(d)
        print(f"[{label}] {'variant':16} {'tokens':>8} {'q_cand':>7} {'q_base':>7} {'diff':>6} worse2+")
        for v, ds in sorted(by.items()):
            sv = sum(d["out"] for d in ds) / sum(d["base_out"] for d in ds) - 1
            qc = sum(float(d["cand"]) for d in ds) / len(ds); qb = sum(float(d["base"]) for d in ds) / len(ds)
            w = sum(1 for d in ds if float(d["cand"]) <= float(d["base"]) - 2)
            print(f"[{label}] {v:16} {sv*100:+7.1f}% {qc:7.2f} {qb:7.2f} {qc-qb:+6.2f} {w}")
    print(f"spent ${lab.spent():.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd"); ap.add_argument("label")
    ap.add_argument("model", nargs="?"); ap.add_argument("variants", nargs="?")
    ap.add_argument("--only-prompts"); ap.add_argument("--only"); ap.add_argument("--judge", default="opus")
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.label, a.model, a.variants.split(","), [int(x) for x in a.only_prompts.split(",")] if a.only_prompts else None)
    elif a.cmd == "judge":
        judge(a.label, a.only.split(",") if a.only else None, a.judge)
    else:
        table(a.label.split(","))
