"""Round 3: general + new coding questions, quality-first. Judge runs every pair twice in swapped order.
Usage:
  python r3.py run   <label> <model> <variants> [--en] [--prompts 0-19]
  python r3.py judge <label> [--only v1,v2]
  python r3.py table <label,...>
"""
import argparse, json, random, re
from concurrent.futures import ThreadPoolExecutor
import lab
from variants import VARIANTS

GENERAL = [
    "اشرح لي كيف يشتغل التضخم وليش الأسعار ترتفع",
    "ابي خطة تمارين أسبوعية للمبتدئين في البيت بدون أدوات",
    "لخص لي أهم أفكار كتاب العادات الذرية",
    "كيف أتعامل مع زميل عمل دايم ينسب شغلي لنفسه؟",
    "اكتب لي رسالة اعتذار لعميل تأخر طلبه أسبوع",
    "وش الفرق بين الطاقة الشمسية وطاقة الرياح من حيث التكلفة والكفاءة؟",
    "ابي جدول رحلة 4 أيام في إسطنبول لعائلة معها أطفال",
    "كيف أحسن نطقي في الإنجليزي وأنا أتعلم بنفسي؟",
    "اكتب قصة قصيرة للأطفال عن أرنب يتعلم الصبر",
    "وش أسباب الصداع المتكرر في الصباح؟ ومتى لازم أروح للطبيب؟",
]
CODING = [
    "اكتب استعلام SQL يجيب أعلى 5 عملاء صرفاً في آخر 3 شهور مع عدد طلباتهم",
    "سوي لي إضافة Chrome بسيطة تحسب عدد الكلمات في الصفحة الحالية",
    "اكتب سكربت C# في Unity يخلي اللاعب يتحرك ويقفز",
    "حلل ملف مبيعات CSV بـ pandas وطلع أكثر المنتجات مبيعاً كل شهر مع رسم بياني",
    "اكتب Dockerfile لتطبيق Node.js مع docker-compose فيه قاعدة بيانات Postgres",
    "اكتب اختبارات وحدة بـ pytest لهذي الدالة:\n```python\ndef discount(price, percent):\n    if percent < 0 or percent > 100: raise ValueError\n    return round(price * (1 - percent/100), 2)\n```",
    "اشرح لي هذا الـ regex وش يسوي: ^(?=.*[A-Z])(?=.*\\d)[A-Za-z\\d@$!%*?&]{8,}$",
    "حوّل هذا الكود لنسخة أنظف وأسرع:\n```python\nresult = []\nfor i in range(len(items)):\n    if items[i] % 2 == 0:\n        result.append(items[i] * items[i])\n```",
    "سوي لعبة منصات بسيطة بـ JavaScript و Canvas: شخصية تقفز بين منصات وتجمع عملات",
    "كيف أربط تطبيق React Native مع API وأعرض البيانات في قائمة مع حالة التحميل والأخطاء؟",
]
PROMPTS = GENERAL + CODING
PROMPTS_EN = [
    "Explain how inflation works and why prices go up",
    "I want a weekly beginner workout plan at home with no equipment",
    "Summarize the main ideas of the book Atomic Habits",
    "How do I deal with a coworker who keeps taking credit for my work?",
    "Write me an apology message to a customer whose order was a week late",
    "What is the difference between solar and wind energy in cost and efficiency?",
    "I want a 4-day itinerary in Istanbul for a family with kids",
    "How can I improve my English pronunciation while learning on my own?",
    "Write a short children's story about a rabbit learning patience",
    "What causes frequent morning headaches? And when should I see a doctor?",
    "Write an SQL query that returns the top 5 customers by spending in the last 3 months with their order counts",
    "Make me a simple Chrome extension that counts the words on the current page",
    "Write a Unity C# script that makes the player move and jump",
    "Analyze a sales CSV with pandas and find the best-selling product each month with a chart",
    "Write a Dockerfile for a Node.js app with a docker-compose that includes a Postgres database",
    "Write pytest unit tests for this function:\n```python\ndef discount(price, percent):\n    if percent < 0 or percent > 100: raise ValueError\n    return round(price * (1 - percent/100), 2)\n```",
    "Explain what this regex does: ^(?=.*[A-Z])(?=.*\\d)[A-Za-z\\d@$!%*?&]{8,}$",
    "Turn this code into a cleaner, faster version:\n```python\nresult = []\nfor i in range(len(items)):\n    if items[i] % 2 == 0:\n        result.append(items[i] * items[i])\n```",
    "Make a simple platformer game in JavaScript and Canvas: a character jumps between platforms and collects coins",
    "How do I connect a React Native app to an API and show the data in a list with loading and error states?",
]
NAMES = {"haiku": "Claude Haiku 5.5", "sonnet": "Claude Sonnet 5.5", "opus": "Claude Opus 5.5", "fable": "Claude Fable 5.2"}

JUDGE_SYS = ("You are a strict, impartial evaluator of AI assistant answers for an Arabic-speaking user. Length is NOT a virtue: "
             "do not reward padding, preamble or repetition, and do not punish brevity unless something the user needed is missing "
             "or worse. Judge correctness, completeness for the user's real need, clarity, Arabic language quality (spelling, "
             "naturalness), and for code: mentally run it and weigh bugs, missing requested features and usability.")
TEMPLATE = """User request:
{q}

=== Answer A ===
{a}

=== Answer B ===
{b}

Score each answer 1-10 for overall quality to this user.
Return ONLY JSON: {{"A": <int>, "B": <int>, "A_issues": "<short>", "B_issues": "<short>"}}"""
R = lab.HERE / "results"


def system_for(model, variant):
    s = (f"The assistant is Claude, created by Anthropic. The current model is {NAMES[model]}. "
         "Claude is chatting with a user in the Claude app. Today's date is 2026-12-12.")
    return s + ("\n\n" + VARIANTS[variant] if VARIANTS[variant] else "")


def run(label, model, variants, english=False, idx=None, workers=5):
    prompts = PROMPTS_EN if english else PROMPTS
    idx = idx or list(range(len(prompts)))
    jobs = [(v, i) for v in variants for i in idx]

    def one(job):
        v, i = job
        r = lab.call(prompts[i], model=model, system=system_for(model, v), tag=f"r3:{label}:{v}")
        r.update(variant=v, prompt=i, model=model, en=english)
        return r

    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(one, jobs))
    p = R / f"r3_{label}.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    p.write_text(json.dumps(old + rows, ensure_ascii=False, indent=1), encoding="utf-8")
    for v in variants:
        xs = [r["out"] for r in rows if r["variant"] == v]
        print(f"{v:16} n={len(xs):3} avg_output={sum(xs)/len(xs):7.0f}")
    print(f"spent ${lab.spent():.2f}")


def _score(q, first, second):
    j = lab.call(TEMPLATE.format(q=q, a=first, b=second), model="opus", system=JUDGE_SYS, tag="r3judge")
    d = json.loads(re.search(r"\{.*\}", j["text"], re.S).group(0))
    return int(d["A"]), int(d["B"]), d.get("A_issues", ""), d.get("B_issues", "")


def judge(label, only=None, base="v0_base"):
    rows = [r for r in json.loads((R / f"r3_{label}.json").read_text(encoding="utf-8")) if not r.get("en")]
    bases = {r["prompt"]: r for r in rows if r["variant"] == base}
    dp = R / f"r3judge_{label}.json"
    done = json.loads(dp.read_text(encoding="utf-8")) if dp.exists() else []
    seen = {(d["variant"], d["prompt"]) for d in done}
    jobs = [r for r in rows if r["variant"] != base and r["prompt"] in bases
            and (not only or r["variant"] in only) and (r["variant"], r["prompt"]) not in seen]

    def one(r):
        q, c, b = PROMPTS[r["prompt"]], r["text"], bases[r["prompt"]]["text"]
        try:
            c1, b1, ci, _ = _score(q, c, b)      # candidate first
            b2, c2, _, ci2 = _score(q, b, c)     # base first
        except Exception:
            return None
        return {"variant": r["variant"], "prompt": r["prompt"], "out": r["out"], "base_out": bases[r["prompt"]]["out"],
                "cand": (c1 + c2) / 2, "base": (b1 + b2) / 2, "issues": ci + " || " + ci2}

    with ThreadPoolExecutor(5) as ex:
        res = [x for x in ex.map(one, jobs) if x]
    done += res
    dp.write_text(json.dumps(done, ensure_ascii=False, indent=1), encoding="utf-8")
    table([label])


def table(labels):
    for label in labels:
        p = R / f"r3judge_{label}.json"
        if not p.exists():
            continue
        done = json.loads(p.read_text(encoding="utf-8"))
        for v in sorted({d["variant"] for d in done}):
            for part, rng in (("all", range(20)), ("general", range(10)), ("coding", range(10, 20))):
                ds = [d for d in done if d["variant"] == v and d["prompt"] in rng]
                if not ds:
                    continue
                sv = sum(d["out"] for d in ds) / sum(d["base_out"] for d in ds) - 1
                qc = sum(d["cand"] for d in ds) / len(ds); qb = sum(d["base"] for d in ds) / len(ds)
                print(f"[{label}] {v:16} {part:8} n={len(ds):2} tokens {sv*100:+6.1f}%  quality {qc:5.2f} vs {qb:5.2f}  diff {qc-qb:+.2f}")
    print(f"spent ${lab.spent():.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd"); ap.add_argument("label"); ap.add_argument("model", nargs="?"); ap.add_argument("variants", nargs="?")
    ap.add_argument("--en", action="store_true"); ap.add_argument("--only"); ap.add_argument("--prompts")
    a = ap.parse_args()
    if a.cmd == "run":
        idx = None
        if a.prompts:
            lo, hi = map(int, a.prompts.split("-")); idx = list(range(lo, hi + 1))
        run(a.label, a.model, a.variants.split(","), a.en, idx)
    elif a.cmd == "judge":
        judge(a.label, a.only.split(",") if a.only else None)
    else:
        table(a.label.split(","))
