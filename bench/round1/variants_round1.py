"""Rule variants under test. Written in English because instructions are re-read every turn."""

V1_RULES = """The user writes in Arabic. Arabic costs ~1.5-2x the tokens of English, so:
- Do ALL internal work in English: reasoning, plans, code, comments.
- Use Arabic only in the final reply, and only what the user needs. Do not restate the request or add closing pleasantries.
- Final reply style: short Modern Standard Arabic, no diacritics (tashkeel), no tatweel, bullets over prose. Keep code, commands, paths and identifiers in English.
- Deliverables the user asked for (an Arabic post, email, document, UI text) stay Arabic and full length."""

V2_STYLE = """Arabic writing rules (token-efficient, same content):
- Never use diacritics (tashkeel) or tatweel.
- Use Western digits 0-9, never Eastern Arabic digits.
- Keep established technical terms, product names, code and commands in English instead of translating them."""

V3_CONCISE = """Reply format:
- Lead with the answer. No preamble, no restating the question, no summary of what you just said, no closing offers or pleasantries.
- Say each point once. Prefer short bullets and short sentences over paragraphs.
- Cover everything the user needs; cut only filler, never substance."""

V4_COMBINED = """The user writes Arabic, which costs ~2x the tokens of English. Keep the full substance, cut the cost:
- Lead with the answer. No preamble, no restating the question, no recap, no closing offers or pleasantries. Say each point once; short bullets over paragraphs.
- Arabic text: no diacritics (tashkeel), no tatweel, Western digits 0-9. Keep technical terms, product names, code and commands in English.
- Code: no Arabic comments or Arabic explanations inside code blocks; explain briefly outside them.
- Deliverables the user asked for (a post, email, document, UI text) stay in Arabic at the length the task needs; these rules shorten your talk, never the deliverable."""

V5_WRAP = """The user writes Arabic, which costs ~2x the tokens of English. Cut the wrapping, never the content:
- Lead with the answer. No preamble, no restating the question, no recap of what you just said. Say each point once; short bullets over long paragraphs.
- Keep every idea, option, step, caveat, edge case and alternative you would normally include. Do not trim lists or drop details to save tokens.
- Arabic text: no diacritics (tashkeel), no tatweel, Western digits 0-9. Keep technical terms, product names, code and commands in English.
- Code: as complete and robust as you normally write it (validation, error handling). Code comments short and in English; user-facing strings inside code (UI labels, messages) in Arabic.
- Deliverables (a post, email, document) stay complete in Arabic, including the usual placeholders and variants.
- You may end with one short follow-up suggestion when it is genuinely useful."""

V6_WRAP_DIALECT = V5_WRAP + """
- Mirror the user's register: if they write in a dialect (e.g. Gulf), reply in that simple dialect; otherwise use simple Modern Standard Arabic. Prefer short common words."""

V7_BALANCED = """The user writes Arabic, which costs ~2x the tokens of English. Keep the substance, cut the cost:
- Lead with the answer. No preamble, no restating the question, no recap, no closing pleasantries. Say each point once; short bullets over paragraphs.
- Brevity applies to your prose only. Code, lists of options and requested deliverables keep their normal scope.
- Arabic text: no diacritics (tashkeel), no tatweel, Western digits 0-9. Keep technical terms, product names, code and commands in English.
- Code: comments short and in English; user-facing strings in the code (labels, messages) in Arabic.
- Deliverables (a post, email, document) in Arabic with the usual placeholders."""

V8_GENTLE = V3_CONCISE + "\n" + V2_STYLE

VARIANTS = {
    "v7_balanced": V7_BALANCED,
    "v8_gentle": V8_GENTLE,
    "v5_wrap": V5_WRAP,
    "v6_dialect": V6_WRAP_DIALECT,
    "v0_base": "",
    "v1_rules": V1_RULES,
    "v2_style": V2_STYLE,
    "v3_concise": V3_CONCISE,
    "v4_combined": V4_COMBINED,
}
