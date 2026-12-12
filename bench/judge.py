"""Blind pairwise quality judge: each variant's reply vs the baseline reply to the same prompt.
Usage: python judge.py <results label> [--base v0_base] [--judge opus]
"""
import argparse, json, random, re
from concurrent.futures import ThreadPoolExecutor
import lab
from chat_exp import PROMPTS_AR

JUDGE_SYS = ("You are a strict, impartial evaluator of AI assistant answers for Arabic-speaking users. "
             "Length is NOT a virtue: do not reward padding, preamble or repetition, and do not punish brevity "
             "unless something the user needed is missing or worse. Judge substance, correctness, completeness "
             "for the user's actual need, clarity, and the quality of any requested deliverable (code, post, email).")

TEMPLATE = """User request (Arabic):
{q}

=== Answer A ===
{a}

=== Answer B ===
{b}

Score each answer 1-10 for overall quality to this user. Then list anything important that one answer has and the other lacks.
Return ONLY JSON: {{"A": <int>, "B": <int>, "A_missing": "<short>", "B_missing": "<short>"}}"""


def judge_pair(q, base, cand, model, tag):
    flip = random.random() < 0.5
    a, b = (cand, base) if flip else (base, cand)
    r = lab.call(TEMPLATE.format(q=q, a=a, b=b), model=model, system=JUDGE_SYS, tag=tag)
    m = re.search(r"\{.*\}", r["text"], re.S)
    d = json.loads(m.group(0))
    cs, bs = (d["A"], d["B"]) if flip else (d["B"], d["A"])
    miss = d.get("A_missing", "") if flip else d.get("B_missing", "")
    return {"cand": cs, "base": bs, "cand_missing": miss}


def main(label, base="v0_base", model="opus", only=None):
    rows = json.loads((lab.HERE / "results" / f"chat_{label}.json").read_text(encoding="utf-8"))
    bases = {r["prompt"]: r for r in rows if r["variant"] == base and r["rep"] == 0}
    jobs = [r for r in rows if r["variant"] != base and (not only or r["variant"] in only)]

    def one(r):
        j = judge_pair(PROMPTS_AR[r["prompt"]], bases[r["prompt"]]["text"], r["text"], model, f"judge:{label}")
        return {"variant": r["variant"], "prompt": r["prompt"], "rep": r["rep"], "out": r["out"],
                "base_out": bases[r["prompt"]]["out"], **j}

    with ThreadPoolExecutor(5) as ex:
        res = list(ex.map(one, jobs))
    (lab.HERE / "results" / f"judge_{label}.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    by = {}
    for r in res:
        by.setdefault(r["variant"], []).append(r)
    print(f"{'variant':14} {'tokens vs base':>15} {'quality cand':>12} {'quality base':>12}  worse-by-2+")
    for v, rs in by.items():
        saved = 1 - sum(r["out"] for r in rs) / sum(r["base_out"] for r in rs)
        qc = sum(r["cand"] for r in rs) / len(rs); qb = sum(r["base"] for r in rs) / len(rs)
        worse = sum(1 for r in rs if r["cand"] <= r["base"] - 2)
        print(f"{v:14} {-saved*100:+14.1f}% {qc:12.2f} {qb:12.2f}  {worse}")
    print(f"spent so far ${lab.spent():.2f}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("label"); ap.add_argument("--base", default="v0_base"); ap.add_argument("--judge", default="opus")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args()
    main(a.label, a.base, a.judge, a.only)
