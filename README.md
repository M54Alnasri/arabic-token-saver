<div dir="rtl">

# موفّر التوكنز العربي

**كلّم Claude بالعربي بتوكنز أقل وجودة أعلى.**

العربي يستهلك توكنز أكثر من الإنجليزي لنفس المعنى. هذه المهارة تقلّل الفرق بحذف الحشو فقط (المقدمات، إعادة السؤال، الخلاصات المكررة) مع الإبقاء على الشرح كاملاً.

## النتائج

اختبار أعمى على 24 سؤال (قصيرة، طويلة، ومصطلحات)، قيّمها Claude Opus:

| النموذج | التوكنز | الجودة |
|---|---|---|
| **Opus** | **أقل 16.5%** | **أعلى** (+0.21) ✅ |
| **Sonnet** | **أقل 15.7%** | مساوية (+0.02) ✅ |
| **Fable** | أقل 1.8% | **أعلى** (+0.22) ✅ |
| Haiku | — | لا ننصح بها |

### العربي مقابل الإنجليزي (Opus)

| | توكنز الرد |
|---|---|
| إنجليزي | 1,260 |
| عربي بدون المهارة | 1,539 (+22%) |
| **عربي مع المهارة** | **1,285 (+2%)** |

## التثبيت

**claude.ai (المتصفح، التطبيق، الجوال):** الإعدادات ← الملف الشخصي ← التفضيلات الشخصية، والصق محتوى الملف المناسب لنموذجك:

- **Opus و Sonnet:** [`claude-ai/preferences.txt`](claude-ai/preferences.txt)
- **Fable:** [`claude-ai/preferences-fable.txt`](claude-ai/preferences-fable.txt)

أو ارفعها كمهارة من الإعدادات ← Capabilities ← Skills: [`arabic-token-saver.zip`](claude-ai/arabic-token-saver.zip) لـ Opus و Sonnet، أو [`arabic-token-saver-fable.zip`](claude-ai/arabic-token-saver-fable.zip) لـ Fable.

**Claude Code:**

</div>

```
/plugin marketplace add M54Alnasri/arabic-token-saver
/plugin install arabic-token-saver@arabic-token-saver
```

---

# Arabic Token Saver

**Talk to Claude in Arabic with fewer tokens and higher quality.**

Arabic takes more tokens than English for the same meaning. This skill narrows the gap by removing filler only (preamble, restating the question, repeated recaps) and keeping the full explanation.

## Results

Blind test on 24 questions (short, long and technical), judged by Claude Opus:

| Model | Tokens | Quality |
|---|---|---|
| **Opus** | **16.5% fewer** | **Higher** (+0.21) ✅ |
| **Sonnet** | **15.7% fewer** | Equal (+0.02) ✅ |
| **Fable** | 1.8% fewer | **Higher** (+0.22) ✅ |
| Haiku | — | Not recommended |

### Arabic vs English (Opus)

| | Reply tokens |
|---|---|
| English | 1,260 |
| Arabic without the skill | 1,539 (+22%) |
| **Arabic with the skill** | **1,285 (+2%)** |

## Install

**claude.ai (web, desktop, mobile):** Settings → Profile → Personal preferences, then paste the file for your model:

- **Opus and Sonnet:** [`claude-ai/preferences.txt`](claude-ai/preferences.txt)
- **Fable:** [`claude-ai/preferences-fable.txt`](claude-ai/preferences-fable.txt)

Or upload it as a skill in Settings → Capabilities → Skills: [`arabic-token-saver.zip`](claude-ai/arabic-token-saver.zip) for Opus and Sonnet, or [`arabic-token-saver-fable.zip`](claude-ai/arabic-token-saver-fable.zip) for Fable.

**Claude Code:** use the two commands above.

---

Test data: [`bench/`](bench/) · License: MIT
