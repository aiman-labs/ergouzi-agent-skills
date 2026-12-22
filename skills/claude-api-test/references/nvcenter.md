# NerveCenter

Reuse the browser's existing NerveCenter session. Preserve the requested model;
the default is the exact ID `claude-opus-5-5`. If it is absent from the fetched
model list, stop that check rather than choosing a similar name.

## Model Authenticity

1. Open [NerveCenter verification](https://nvcenter.cc/verify) and select
   发起检测 → 手动填写.
2. Fill the current target's API 地址 and API Key after credential transmission
   is authorized. Select 获取模型列表 and choose the exact target model.
3. Set 请求格式 to 自动. Use the agreed verification preset, defaulting to
   全面深度验真, and leave extra checks off.
4. Verify the target and select 开始检测 once. Wait for the report; if needed,
   open this task from 我的检测 without starting another check.

Return the site's verdict, overall score, pass/warning/failure counts, key
anomalies, report link, and public visibility status when available. Explain
that a fingerprint assessment is not definitive proof of model identity.

## Signature Tracing

1. Open [NerveCenter signature tracing](https://nvcenter.cc/sigtrace), use
   检测中转站, and select 基础版签名溯源 unless the user specifies otherwise.
2. Fill the current API URL and key after credential transmission is authorized.
   Keep 在本机记住地址和 Key disabled.
3. Fetch the model list and choose the exact target model.
4. Default to five requests per model. Honor a user-specified count from 1–10;
   clarify requests outside that range.
5. Verify the target and select 开始检测 once. Wait for this check's result.

Return the site's verdict, signature count, reuse rate, model comparison,
available timing fields, and any report link. Report only fields actually
provided by the page. For `claude-opus-5-5`, signature timestamps are encrypted:
the basic check can only inspect repetition and cannot establish whether a
response was generated in real time. Preserve an “unable to determine” result.
