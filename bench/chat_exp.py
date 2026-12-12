"""Chat experiment: run each rule variant over the Arabic test prompts and record tokens + replies.
Usage: python chat_exp.py <label> <model> <variant,variant,...> [--reps N] [--en]
"""
import argparse, json
from concurrent.futures import ThreadPoolExecutor
import lab
from variants import VARIANTS

PROMPTS_AR = [
    "اشرح لي الفرق بين الذكاء الاصطناعي والتعلم الآلي",
    "كيف أنظم وقتي وأنا أدرس وأشتغل بنفس الوقت؟",
    "اكتب لي كود بايثون يقرأ ملف CSV ويحسب متوسط عمود السعر",
    "سو لي آلة حاسبة بسيطة بـ HTML وCSS وJavaScript في ملف واحد",
    "اكتب لي بوست انستقرام عن افتتاح مقهى جديد في الرياض",
    "عندي خطأ TypeError: 'NoneType' object is not subscriptable وش معناه وكيف أحله؟",
    "أيهما أفضل للمبتدئ: بايثون أو جافاسكربت؟",
    "اكتب إيميل رسمي لمديري أطلب فيه إجازة 3 أيام",
    "وش أسباب ارتفاع حرارة اللابتوب وكيف أخفضها؟",
    "ابي افكار هدايا لأخوي يحب القيمنق بميزانية 300 ريال",
]
PROMPTS_EN = [
    "Explain the difference between artificial intelligence and machine learning",
    "How do I organize my time while studying and working at the same time?",
    "Write me Python code that reads a CSV file and calculates the average of the price column",
    "Make me a simple calculator in HTML, CSS and JavaScript in one file",
    "Write an Instagram post about the opening of a new cafe in Riyadh",
    "I have an error TypeError: 'NoneType' object is not subscriptable, what does it mean and how do I fix it?",
    "Which is better for a beginner: Python or JavaScript?",
    "Write a formal email to my manager asking for 3 days of leave",
    "What causes a laptop to overheat and how do I cool it down?",
    "I want gift ideas for my brother who loves gaming, budget 300 riyals",
]


def run(label, model, variants, reps=1, english=False, workers=4):
    prompts = PROMPTS_EN if english else PROMPTS_AR
    jobs = [(v, i, r) for v in variants for i in range(len(prompts)) for r in range(reps)]

    def one(job):
        v, i, r = job
        system = lab.CHAT_SYSTEM + ("\n\n" + VARIANTS[v] if VARIANTS[v] else "")
        res = lab.call(prompts[i], model=model, system=system, tag=f"{label}:{v}")
        res.update(variant=v, prompt=i, rep=r)
        return res

    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(one, jobs))
    path = lab.HERE / "results" / f"chat_{label}.json"
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    summary(rows)
    print(f"spent so far ${lab.spent():.2f}")


def summary(rows):
    by = {}
    for r in rows:
        by.setdefault(r["variant"], []).append(r)
    for v, rs in by.items():
        out = sum(r["out"] for r in rs) / len(rs)
        print(f"{v:14} n={len(rs):3} avg_output={out:7.0f}  avg_chars={sum(len(r['text']) for r in rs)/len(rs):6.0f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("label"); ap.add_argument("model"); ap.add_argument("variants")
    ap.add_argument("--reps", type=int, default=1); ap.add_argument("--en", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    run(a.label, a.model, a.variants.split(","), a.reps, a.en, a.workers)
