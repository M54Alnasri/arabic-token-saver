<div dir="rtl">

# موفّر التوكنز العربي — Arabic Token Saver

تكلم Claude بالعربي: توكنز أقل، وجودة مساوية أو أعلى.

## النتيجة النهائية (الجولتان 4 و5، ديسمبر 2026)

24 سؤال: قصيرة جداً، طويلة جداً، وغريبة ومصطلحات. كل إجابة قيّمها Claude Opus تقييماً أعمى **مرتين بترتيب معكوس**. لكل نموذج النسخة التي أعطته أفضل نتيجة:

| النموذج | الملف | توكنز الرد بدون المهارة | مع المهارة | فرق الجودة (من 10) |
|---|---|---|---|---|
| **Opus 5.5** | `preferences.txt` | 1,539 | 1,285 (**-16.5%**) | **+0.21** ✅ |
| **Sonnet 5.5** | `preferences.txt` | 1,004 | 844 (**-15.7%**) | **+0.02** ✅ |
| **Fable 5.2** | `preferences-fable.txt` | 1,093 | 1,081 (**-1.8%**) | **+0.22** ✅ |
| Haiku 5.5 | بدون مهارة | 1,580 | — | — |

- **Opus بأعلى جودة:** إذا تفضّل الجودة على التوفير، استخدم [`preferences-fable.txt`](claude-ai/preferences-fable.txt) مع Opus أيضاً: الجودة **+0.39** والتوكنز +2.9%.
- **Haiku:** كل النسخ خفّضت جودته (أفضلها -0.14)، فلا تستخدم المهارة معه.

### العربي مقابل الإنجليزي (نفس الأسئلة، متوسط توكنز الرد)

| النموذج | إنجليزي | عربي بدون المهارة | عربي مع المهارة |
|---|---|---|---|
| Opus | 1,260 | 1,539 (+22%) | 1,285 (**+2%**) |
| Sonnet | 767 | 1,004 (+31%) | 844 (+10%) |
| Fable | 863 | 1,093 (+27%) | 1,081 (+25%) |
| Haiku | 1,177 | 1,580 (+34%) | بدون مهارة |

المهارة للعربي فقط؛ الكتابة بالإنجليزي لا تتغير.

## ما الذي تفعله المهارة؟
خمس قواعد فقط (كل قاعدة إضافية تزيد "التفكير الداخلي" للنموذج وتكلف توكنز):
- جواب مباشر بدون مقدمة أو خاتمة مكررة، مع الإبقاء على الشرح.
- إملاء صحيح (الهمزة والتنوين) بدون تشكيل أو تطويل، فالتشكيل يضاعف التوكنز أكثر من مرتين.
- الكتابة الرسمية (إيميلات، رسائل، قصص) بفصحى سليمة، والدردشة تجاري لهجة المستخدم.
- الكود والمصطلحات البرمجية بالإنجليزي، والباقي عربي طبيعي.
- عند تعديل كود سابق ترسل التغييرات فقط.

## التثبيت

### claude.ai (المتصفح والتطبيق والجوال)
**الأفضل:** الإعدادات ← الملف الشخصي ← التفضيلات الشخصية، والصق محتوى [`claude-ai/preferences.txt`](claude-ai/preferences.txt) (لـ Opus و Sonnet) أو [`claude-ai/preferences-fable.txt`](claude-ai/preferences-fable.txt) (لـ Fable).

**أو كمهارة:** الإعدادات ← Capabilities ← Skills ← رفع [`claude-ai/arabic-token-saver.zip`](claude-ai/arabic-token-saver.zip) (Opus و Sonnet) أو [`claude-ai/arabic-token-saver-fable.zip`](claude-ai/arabic-token-saver-fable.zip) (Fable). ثبّت واحدة فقط.


### Claude Code
</div>

```
/plugin marketplace add mohammed544work-ship-it/arabic-token-saver
/plugin install arabic-token-saver@arabic-token-saver
```

<div dir="rtl">

> في Claude Code لم نقِس هذه النسخة بعد، والنسخ السابقة كانت نتائجها هناك غير حاسمة.

## ماذا تعلمنا (5 جولات، 94.74$)
1. **أي ذكر لـ "التكلفة" أو "الاختصار" يجعل النموذج يقلّص المحتوى نفسه** فتنقص الجودة.
2. **أي "حافظ على كل التفاصيل" يجعله يطوّل** (+36% توكنز).
3. **الصياغة المحايدة التي تحذف الحشو فقط هي التي تحقق الاثنين**: توكنز أقل وجودة أعلى.
4. "بدون تشكيل" وحدها جعلت النماذج تحذف الهمزات، فصارت القاعدة: إملاء صحيح بدون تشكيل.
5. ترك المصطلحات بالإنجليزي مفيد في البرمجة ومضر في المواضيع العامة.
6. **القواعد الكثيرة أو المشروطة ترفع التفكير الداخلي المخفي** (Fable: من 259 إلى 441 توكن). القواعد القليلة البسيطة تبقيه على حاله.
7. **جملة "طبّق هذه القواعد مباشرة بدون تفكير فيها"** أرجعت تفكير Fable لمستواه الطبيعي: نفس الجودة (+0.22) بتوكنز -1.8% بدل +12.7%.

## أعد التجارب بنفسك
المجلد [`bench/`](bench/) فيه كل السكربتات والبيانات: [`bench/all_rounds_summary.json`](bench/all_rounds_summary.json) ملخص كل الجولات، والبيانات الخام لكل جولة في `round1/` إلى `round5/`.

</div>

---

## English summary

**Arabic Token Saver** makes Claude answer Arabic speakers with fewer tokens and equal or better quality. Arabic costs about 2x the tokens of English for the same meaning; these short style rules remove filler (preamble, restating, recaps), avoid costly diacritics, and keep code terms in English, without cutting explanation.

Tested over 5 rounds (about $95 of real runs). On the final set, 24 short, long and unusual questions were each judged blind by Claude Opus, twice in swapped order:

| Model | File | Output tokens (no rules → rules) | Quality change (/10) |
|---|---|---|---|
| Opus 5.5 | `claude-ai/preferences.txt` | 1,539 → 1,285 (-16.5%) | +0.21 |
| Sonnet 5.5 | `claude-ai/preferences.txt` | 1,004 → 844 (-15.7%) | +0.02 |
| Fable 5.2 | `claude-ai/preferences-fable.txt` | 1,093 → 1,081 (-1.8%) | +0.22 |
| Haiku 5.5 | none (quality dropped with every version) | – | – |

Arabic vs English on the same questions (Opus): English 1,260 tokens, Arabic without rules 1,539 (+22%), Arabic with rules 1,285 (+2%).

**Install on claude.ai:** paste the file's text into Settings → Profile → Personal preferences, or upload the matching skill zip in Settings → Capabilities → Skills. **Claude Code:** see the commands above. License: MIT.
