---
name: nvcenter-test
description: 'Use NerveCenter to check API model authenticity, trace response signatures, or run both checks for a user-provided API URL and key. Use when the user names a check category or verification preset, or supplies connection details to continue an existing check.'
compatibility: 'Requires browser automation, network access to nvcenter.cc and the target API, a NerveCenter browser session, and a user-provided API key.'
license: MIT
metadata:
  author: aiman-labs
  version: '0.1.0'
---

# NerveCenter Checks

Use the API URL and key supplied for the current task. Default to the exact
model ID `claude-opus-5-5` and reuse the browser's existing login session.

## Scope

- Identify model authenticity checking (模型验真), signature tracing (签名溯源),
  or both. A named preset such as 快速验真 selects model authenticity checking
  with that preset.
- If only a URL and key are supplied and the conversation does not establish a
  category, ask which category to run. Clarify ambiguous preset names.
- Before execution, state the category, preset, and model in one sentence.
  Once the scope is clear, proceed. Default to 全面深度验真 for model authenticity
  and 基础版签名溯源 for signature tracing.
- For both categories, run model authenticity first, then signature tracing.
  Process multiple keys sequentially as well.

## Model Authenticity

1. Open [NerveCenter verification](https://nvcenter.cc/verify) and select
   发起检测 → 手动填写.
2. Fill API 地址 and API Key, select 获取模型列表, and choose the exact target
   model. If it is absent, stop rather than selecting a similar name.
3. Set 请求格式 to 自动, select the agreed preset, and leave extra checks off.
4. Select 开始检测 once. Wait for the report; if needed, open this task from
   我的检测.

Return the site's verdict, overall score, pass/warning/failure counts, key
anomalies, report link, and public visibility status. Explain that a fingerprint
assessment is not definitive proof of model identity.

## Signature Tracing

1. Open [NerveCenter signature tracing](https://nvcenter.cc/sigtrace) and use
   检测中转站.
2. Fill the API URL and key. Keep 在本机记住地址和 Key disabled.
3. Fetch the model list and choose the exact target model. If it is absent,
   stop rather than substituting another model.
4. Default to five requests per model. Honor a user-specified count from 1–10;
   clarify requests outside that range.
5. Select 开始检测 once and wait for the result.

Return the site's verdict, signature count, reuse rate, model comparison,
available timing fields, and any report link. Report only fields actually
provided by the page. For `claude-opus-5-5`, signature timestamps are encrypted:
the basic check can only inspect repetition and cannot establish whether a
response was generated in real time. Preserve an “unable to determine” result.

## Credentials, Side Effects, And Failure Rules

- Only submit checks explicitly requested by the user. Before submission,
  disclose that the API URL and key are supplied to NerveCenter, requests may
  consume the key's quota, and the site may automatically publish reports.
  Obtain confirmation if those external effects are not already authorized.
- Mask keys in replies and never write them to files. Keep any credential
  persistence option disabled.
- This Skill has no bundled executables or destructive operations; it uses
  browser automation and the website's network requests.
- Submit each check only once. If it remains incomplete after ten minutes,
  return its current status and available link without resubmitting.
- Hand control to the user when login or a CAPTCHA requires their action.
- Stop and explain authentication failures, insufficient quota, or rate limits.
  Do not claim an incomplete check succeeded.
