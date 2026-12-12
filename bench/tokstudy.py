"""Tokenizer study: exact token count of text variants (input tokens minus an empty baseline)."""
import json, sys
import lab

SYS = "Reply with exactly: ok"
SAMPLES = {
    "en": "To speed up your website, compress images, enable browser caching, and use a content delivery network. "
          "Then measure the load time again to make sure the changes helped.",
    "ar_msa": "لتسريع موقعك، اضغط الصور، وفعّل التخزين المؤقت في المتصفح، واستخدم شبكة توصيل المحتوى. "
              "ثم قس زمن التحميل مرة أخرى للتأكد من أن التغييرات ساعدت.",
    "ar_msa_no_shadda": "لتسريع موقعك، اضغط الصور، وفعل التخزين المؤقت في المتصفح، واستخدم شبكة توصيل المحتوى. "
                        "ثم قس زمن التحميل مرة أخرى للتأكد من أن التغييرات ساعدت.",
    "ar_tashkeel": "لِتَسْرِيعِ مَوْقِعِكَ، اضْغَطِ الصُّوَرَ، وَفَعِّلِ التَّخْزِينَ المُؤَقَّتَ فِي المُتَصَفِّحِ، وَاسْتَخْدِمْ شَبَكَةَ تَوْصِيلِ المُحْتَوَى. "
                   "ثُمَّ قِسْ زَمَنَ التَّحْمِيلِ مَرَّةً أُخْرَى لِلتَّأَكُّدِ مِنْ أَنَّ التَّغْيِيرَاتِ سَاعَدَتْ.",
    "ar_tech_en": "لتسريع موقعك، اضغط الصور، وفعل browser caching، واستخدم CDN. "
                  "ثم قس load time مرة أخرى للتأكد من أن التغييرات ساعدت.",
    "ar_gulf": "عشان تسرع موقعك، اضغط الصور، وشغل الكاش في المتصفح، واستخدم CDN. "
               "بعدين قيس وقت التحميل مرة ثانية عشان تتأكد إن التعديلات نفعت.",
    "ar_tatweel": "لتســريع موقعــك، اضغــط الصــور، وفعل التخزيــن المؤقت في المتصفــح، واستخدم شبكة توصيل المحتوى. "
                  "ثم قس زمن التحميل مرة أخرى للتأكد من أن التغييرات ساعدت.",
    "ar_short": "لتسريع الموقع: اضغط الصور، فعل الكاش، استخدم CDN، ثم أعد قياس التحميل.",
    "en_short": "Speed up the site: compress images, enable caching, use a CDN, then re-measure load time.",
    "num_en": "Prices: 1250, 3400, 99.5 and 2026.",
    "num_ar": "الأسعار: ١٢٥٠، ٣٤٠٠، ٩٩٫٥ و٢٠٢٦.",
    "num_mix": "الأسعار: 1250، 3400، 99.5 و2026.",
}


def count(text, model):
    r = lab.call(text, model=model, system=SYS, tag="tok")
    return r["in"] + r["cache_r"] + r["cache_w"]


def main(model="haiku", keys=None):
    base = count(".", model) - 1
    out = {}
    for k, t in SAMPLES.items():
        if keys and k not in keys:
            continue
        n = count(t, model) - base
        out[k] = {"tokens": n, "chars": len(t), "chars_per_token": round(len(t) / n, 2)}
        print(f"{k:18} tokens={n:4} chars={len(t):4} chars/token={len(t)/n:.2f}", flush=True)
    path = lab.HERE / f"tokstudy_{model}.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "haiku", sys.argv[2:] or None)
