"""Round 4 (final): short, long and unusual questions, quality-first. Judge runs every pair twice in swapped order.
Usage:
  python r4.py run   <label> <model> <variants> [--en] [--prompts 0-19]
  python r4.py judge <label> [--only v1,v2]
  python r4.py table <label,...>
"""
import argparse, json, random, re
from concurrent.futures import ThreadPoolExecutor
import lab
from variants import VARIANTS

SHORT = [
    "API؟",
    "وش يعني بلوك تشين باختصار",
    "ليش السماء زرقاء",
    "git rebase ولا merge؟",
    "كم ساعة نوم أحتاج",
    "فكرة اسم لمقهى",
    "useEffect يشتغل مرتين ليش",
    "اعطني نكتة",
]
LONG = [
    "عندي متجر عبايات أونلاين على سلة صار له سنة، المبيعات كانت ممتازة أول ست شهور بعدين نزلت تقريباً للنص. أصرف على إعلانات سناب وتيك توك حوالي 4000 ريال بالشهر، ونسبة الإرجاع عندي عالية تقريباً 18% وأغلب السبب المقاس. العملاء يمدحون الخامة بس يشتكون من التوصيل المتأخر لأني أتعامل مع مورد خارجي. عندي فريق صغير: أنا وأختي وموظفة خدمة عملاء. ابي خطة واضحة للثلاث شهور الجاية أرجع فيها المبيعات وأقلل الإرجاع بدون ما أزيد الميزانية.",
    "يا جماعة عندي هالدالة بالجافاسكربت المفروض تحسب مجموع السلة بعد الخصم والضريبة بس النتيجة تطلع غلط أحياناً وأحياناً تطلع NaN، وكمان لما السلة فاضية يطلع خطأ:\n```js\nfunction total(cart, coupon) {\n  let sum;\n  cart.forEach(i => { sum += i.price * i.qty });\n  if (coupon.type = 'percent') sum = sum - sum * coupon.value / 100;\n  else sum = sum - coupon.value;\n  return sum * 1.15;\n}\n```\nالكوبون أحياناً يكون null. وش المشاكل وكيف أصلحها؟",
    "أنا طالب ثالث ثانوي علمي، نسبتي المتوقعة 96% وقدراتي 88 وتحصيلي 85. أهلي يبون أدخل طب لأن عمي دكتور، بس أنا أحب البرمجة وأسوي مشاريع صغيرة بالبايثون من سنتين وسويت بوت ديسكورد يستخدمه 300 شخص. خايف إني أختار علوم الحاسب وأندم أو أدخل طب وأكره حياتي. كمان أسمع إن الذكاء الاصطناعي بياخذ وظائف المبرمجين. ساعدني أفكر بطريقة منظمة وأوصل لقرار.",
    "عندنا نظام Laravel monolith عمره 6 سنوات، فيه حوالي 50 ألف مستخدم نشط يومياً، قاعدة البيانات MySQL وحدة وحجمها 400GB، وصفحات التقارير صارت بطيئة جداً (تاخذ 20 ثانية). الفريق 5 مطورين وأغلبهم يعرفون PHP بس. الإدارة تبي نتحول لـ microservices لأنهم سمعوا إنها أسرع. وش رأيك وش الخطوات العملية اللي تنصحنا فيها؟",
    "اكتب قصة قصيرة (حوالي 300 كلمة) عن صياد لؤلؤ في الخليج قبل اكتشاف النفط، تكون من منظور ابنه الصغير، فيها لحظة خوف في البحر ونهاية فيها أمل، وبأسلوب أدبي بسيط يناسب طلاب المتوسط.",
    "وصلني هالإيميل من عميل: \"السلام عليكم، طلبنا منكم تصميم الهوية قبل شهر واتفقنا على التسليم الأسبوع الماضي، وللحين ما وصلنا شي، وصار عندنا إطلاق بعد عشرة أيام. صراحة محبطين وندرس نلغي العقد.\" التأخير كان لأن العميل نفسه تأخر بإرسال المحتوى أسبوعين، بس ما أبي أخسره. اكتب لي رد احترافي.",
    "هذي مصاريفي آخر 3 شهور بالريال:\nسبتمبر: إيجار 3500، أكل 2100، مطاعم 1400، بنزين 600، اشتراكات 320، تسوق 1900\nأكتوبر: إيجار 3500، أكل 1900، مطاعم 2200، بنزين 650، اشتراكات 320، تسوق 2600\nنوفمبر: إيجار 3500، أكل 2000، مطاعم 2500، بنزين 700، اشتراكات 410، تسوق 3100\nراتبي 12000. حلل وضعي وقل لي وين المشكلة وكيف أوفر 2000 بالشهر.",
    "عندي فكرة لعبة جوال: اللاعب يدير مقهى صغير في حارة شعبية، يخدم زبائن لكل واحد قصة، ويطور المقهى مع الوقت، وفيه ميني قيمز لتحضير القهوة. ابيها تكون أوفلاين ومجانية مع مشتريات بسيطة. أنا مبرمج لحالي وعندي خبرة بسيطة في Unity. اقترح علي الميكانيكس الأساسية، التقنية المناسبة، وخطة MVP واقعية لثلاث شهور.",
]
UNUSUAL = [
    "وش الفرق بين idempotent و pure function مع أمثلة",
    "عطني regex يطابق أرقام الجوال السعودية",
    "كيف أسوي shader يعطي تأثير الماء في Godot 4",
    "ليه البطيخ يطفو على الماء والعنب يغرق؟",
    "ابي أمر ffmpeg يقص أول 30 ثانية من الفيديو ويحوله لـ 720p",
    "اشرح CAP theorem بمثال من الواقع",
    "عندي خطأ CORS policy: No 'Access-Control-Allow-Origin' وأنا مستخدم Express",
    "ترجم مصطلح technical debt للعربي بشكل طبيعي واشرحه لمدير غير تقني",
]
PROMPTS = SHORT + LONG + UNUSUAL
PROMPTS_EN = [
    "API?", "What is blockchain, briefly", "Why is the sky blue", "git rebase or merge?", "How many hours of sleep do I need",
    "A name idea for a cafe", "Why does useEffect run twice", "Tell me a joke",
    "I have an online abaya store on Salla for a year. Sales were great for the first six months, then dropped to about half. I spend about 4000 riyals a month on Snapchat and TikTok ads, and my return rate is high, about 18%, mostly because of sizing. Customers praise the fabric but complain about late delivery because I use an external supplier. My team is small: me, my sister and a customer-service employee. I want a clear plan for the next three months to bring sales back and reduce returns without increasing the budget.",
    "Guys, I have this JavaScript function that should compute the cart total after discount and tax, but the result is sometimes wrong and sometimes NaN, and when the cart is empty it throws:\n```js\nfunction total(cart, coupon) {\n  let sum;\n  cart.forEach(i => { sum += i.price * i.qty });\n  if (coupon.type = 'percent') sum = sum - sum * coupon.value / 100;\n  else sum = sum - coupon.value;\n  return sum * 1.15;\n}\n```\nThe coupon is sometimes null. What are the problems and how do I fix them?",
    "I'm a final-year high school science student. My expected GPA is 96%, aptitude test 88 and achievement test 85. My parents want me to study medicine because my uncle is a doctor, but I love programming and have built small Python projects for two years, including a Discord bot used by 300 people. I'm afraid I'll pick computer science and regret it, or study medicine and hate my life. I also hear AI will take programmers' jobs. Help me think in an organized way and reach a decision.",
    "We have a 6-year-old Laravel monolith with about 50k daily active users, a single 400GB MySQL database, and report pages have become very slow (20 seconds). The team is 5 developers, mostly PHP only. Management wants to move to microservices because they heard it is faster. What do you think, and what practical steps do you recommend?",
    "Write a short story (about 300 words) about a pearl diver in the Gulf before oil was discovered, from the point of view of his young son, with a moment of fear at sea and a hopeful ending, in a simple literary style suitable for middle-school students.",
    "I got this email from a client: \"Hello, we asked you to design the brand identity a month ago and agreed on delivery last week, and we still have nothing, and we have a launch in ten days. Frankly we are frustrated and considering cancelling the contract.\" The delay was because the client was two weeks late sending the content, but I don't want to lose them. Write me a professional reply.",
    "These are my expenses for the last 3 months in riyals:\nSeptember: rent 3500, groceries 2100, restaurants 1400, fuel 600, subscriptions 320, shopping 1900\nOctober: rent 3500, groceries 1900, restaurants 2200, fuel 650, subscriptions 320, shopping 2600\nNovember: rent 3500, groceries 2000, restaurants 2500, fuel 700, subscriptions 410, shopping 3100\nMy salary is 12000. Analyze my situation, tell me where the problem is and how to save 2000 a month.",
    "I have a mobile game idea: the player runs a small cafe in a traditional neighborhood, serves customers who each have a story, upgrades the cafe over time, and there are mini-games for making coffee. I want it offline and free with small in-app purchases. I'm a solo developer with a little Unity experience. Suggest the core mechanics, the right tech, and a realistic 3-month MVP plan.",
    "What is the difference between idempotent and pure function, with examples",
    "Give me a regex that matches Saudi mobile numbers",
    "How do I make a water effect shader in Godot 4",
    "Why does a watermelon float on water while grapes sink?",
    "I want an ffmpeg command that cuts the first 30 seconds of a video and converts it to 720p",
    "Explain the CAP theorem with a real-world example",
    "I get a CORS error: No 'Access-Control-Allow-Origin' and I'm using Express",
    "Translate the term technical debt into natural Arabic and explain it to a non-technical manager",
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
        r = lab.call(prompts[i], model=model, system=system_for(model, v), tag=f"r4:{label}:{v}")
        r.update(variant=v, prompt=i, model=model, en=english)
        return r

    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(one, jobs))
    p = R / f"r5_{label}.json"
    old = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    p.write_text(json.dumps(old + rows, ensure_ascii=False, indent=1), encoding="utf-8")
    for v in variants:
        xs = [r["out"] for r in rows if r["variant"] == v]
        print(f"{v:16} n={len(xs):3} avg_output={sum(xs)/len(xs):7.0f}")
    print(f"spent ${lab.spent():.2f}")


def _score(q, first, second, tries=2):
    for t in range(tries):
        try:
            return _score1(q, first, second)
        except (ValueError, KeyError, AttributeError, TypeError):
            if t == tries - 1:
                raise


def _score1(q, first, second):
    j = lab.call(TEMPLATE.format(q=q, a=first, b=second), model="opus", system=JUDGE_SYS, tag="r4judge")
    d = json.loads(re.search(r"\{.*\}", j["text"], re.S).group(0))
    return int(round(float(d["A"]))), int(round(float(d["B"]))), d.get("A_issues", ""), d.get("B_issues", "")


def judge(label, only=None, base="v0_base"):
    rows = [r for r in json.loads((R / f"r5_{label}.json").read_text(encoding="utf-8")) if not r.get("en")]
    bases = {r["prompt"]: r for r in rows if r["variant"] == base}
    dp = R / f"r5judge_{label}.json"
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
        p = R / f"r5judge_{label}.json"
        if not p.exists():
            continue
        done = json.loads(p.read_text(encoding="utf-8"))
        for v in sorted({d["variant"] for d in done}):
            for part, rng in (("all", range(24)), ("short", range(8)), ("long", range(8, 16)), ("unusual", range(16, 24))):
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
