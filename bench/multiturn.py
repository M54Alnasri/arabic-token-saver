"""Multi-turn chat: whole conversations, where earlier Arabic replies are re-sent every turn.
Usage: python multiturn.py <label> <model> <variant,...> [--reps N] [--en] [--effort high]
Counts total tokens the model processed (input incl. cache) and produced over the conversation.
"""
import argparse, json
from concurrent.futures import ThreadPoolExecutor
import lab
from variants import VARIANTS

CONVOS_AR = [
    ["أبي أسوي موقع بسيط لمتجر عطور صغير، وش أحتاج أتعلم؟",
     "طيب ابدأ معي بصفحة رئيسية HTML فيها عنوان المتجر وثلاث منتجات",
     "أضف زر سلة يزيد العداد لما أضغط على أي منتج",
     "كيف أرفع الموقع على الإنترنت مجاناً؟"],
    ["عندي مقابلة عمل بعد أسبوع كمحلل بيانات، كيف أستعد؟",
     "وش أكثر الأسئلة التقنية اللي ممكن يسألوني عنها في SQL؟",
     "اعطني مثال سؤال صعب مع حله",
     "واذا سألوني عن نقاط ضعفي وش أقول؟"],
]
CONVOS_EN = [
    ["I want to build a simple website for a small perfume shop, what do I need to learn?",
     "OK, start with a homepage in HTML with the shop name and three products",
     "Add a cart button that increments a counter when I click any product",
     "How do I put the site online for free?"],
    ["I have a job interview in a week as a data analyst, how do I prepare?",
     "What are the most common technical SQL questions they might ask me?",
     "Give me an example of a hard question with its solution",
     "And if they ask about my weaknesses, what should I say?"],
]


def convo(turns, model, system, tag, extra):
    sid, tot_in, tot_out, texts = None, 0, 0, []
    for t in turns:
        r = lab.call(t, model=model, system=system, resume=sid, tag=tag, extra=extra)
        sid = r["session"]
        tot_in += r["in"] + r["cache_r"] + r["cache_w"]
        tot_out += r["out"]
        texts.append(r["text"])
    return {"in": tot_in, "out": tot_out, "texts": texts}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("label"); ap.add_argument("model"); ap.add_argument("variants")
    ap.add_argument("--reps", type=int, default=1); ap.add_argument("--en", action="store_true")
    ap.add_argument("--effort")
    a = ap.parse_args()
    convos = CONVOS_EN if a.en else CONVOS_AR
    extra = ["--effort", a.effort] if a.effort else []
    jobs = [(v, i, r) for v in a.variants.split(",") for i in range(len(convos)) for r in range(a.reps)]

    def one(job):
        v, i, r = job
        system = lab.CHAT_SYSTEM + ("\n\n" + VARIANTS[v] if VARIANTS[v] else "")
        res = convo(convos[i], a.model, system, f"mt:{a.label}:{v}", extra)
        res.update(variant=v, convo=i, rep=r)
        return res

    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(one, jobs))
    (lab.HERE / "results" / f"mt_{a.label}.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    by = {}
    for r in rows:
        by.setdefault(r["variant"], []).append(r)
    for v, rs in by.items():
        print(f"{v:14} n={len(rs)} avg_input={sum(r['in'] for r in rs)/len(rs):8.0f} avg_output={sum(r['out'] for r in rs)/len(rs):7.0f}")
    print(f"spent so far ${lab.spent():.2f}")


if __name__ == "__main__":
    main()
