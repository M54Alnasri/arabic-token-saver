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

### 1. تطبيق Claude (الجوال، الكمبيوتر، المتصفح)

انسخ هذا النص (زر النسخ في زاوية المربع):

</div>

```
Reply style for this Arabic-speaking user:
- Answer directly: no preamble, no restating the question, no recap or closing lines. Cut filler, not explanation.
- Correct Arabic spelling (hamza, tanween alif as in مثلاً), no other tashkeel, no tatweel.
- Formal writing (emails, letters, stories) in polished Modern Standard Arabic; casual chat may mirror the user's dialect.
- Code, commands and programming terms in English; everything else in natural Arabic.
- When changing code you already gave, show only the changes and where they go.
```

<div dir="rtl">

ثم في تطبيق Claude:

1. افتح **Settings**.
2. اختر **Your Claude**.
3. اضغط على خانة **Instructions**، والصق النص واحفظ.

إذا فيها نص قديم، الصق المهارة تحته ولا تمسحه.

يتطبق تلقائياً على كل محادثة جديدة، في كل أجهزتك.

- النص أعلاه لـ **Opus و Sonnet**. إذا تستخدم **Fable**، انسخ بدلاً منه [`preferences-fable.txt`](claude-ai/preferences-fable.txt).
- اترك النص بالإنجليزي: Claude يرد عليك بالعربي، والإنجليزي أقل توكنز.

### 2. Claude Code

</div>

```
/plugin marketplace add M54Alnasri/arabic-token-saver
/plugin install arabic-token-saver@arabic-token-saver
```

<div dir="rtl">

الإضافة تشتغل في Claude Code فقط. **إذا تستخدم تطبيق Claude أيضاً، لازم تسوي الخطوة 1** (تلصق النص في Instructions).

</div>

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

### 1. Claude app (mobile, desktop, web)

Copy this text (copy button in the box corner):

```
Reply style for this Arabic-speaking user:
- Answer directly: no preamble, no restating the question, no recap or closing lines. Cut filler, not explanation.
- Correct Arabic spelling (hamza, tanween alif as in مثلاً), no other tashkeel, no tatweel.
- Formal writing (emails, letters, stories) in polished Modern Standard Arabic; casual chat may mirror the user's dialect.
- Code, commands and programming terms in English; everything else in natural Arabic.
- When changing code you already gave, show only the changes and where they go.
```

Then in the Claude app:

1. Open **Settings**.
2. Choose **Your Claude**.
3. Tap the **Instructions** field, paste the text and save.

If there is already text there, paste below it; don't delete it.

It applies automatically to every new chat, on all your devices.

- The text above is for **Opus and Sonnet**. On **Fable**, copy [`preferences-fable.txt`](claude-ai/preferences-fable.txt) instead.
- Keep it in English: Claude still replies in Arabic, and English costs fewer tokens.

### 2. Claude Code

```
/plugin marketplace add M54Alnasri/arabic-token-saver
/plugin install arabic-token-saver@arabic-token-saver
```

The plugin works in Claude Code only. **If you also use the Claude app, do step 1 too** (paste the text into Instructions).

---

Test data: [`bench/`](bench/) · License: MIT
