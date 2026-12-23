# Submission status for #128 (partial)

Attempted on 2026-12-23 with the documented form fields.

Command (from `erdos/128/`):

```
curl -s -o /tmp/submit_response.html -w 'HTTP %{http_code}\n' -X POST \
  https://erdosproblemaday.com/submit \
  --data-urlencode 'problem=128' \
  --data-urlencode 'claim=partial' \
  --data-urlencode 'links=https://github.com/TheAlex9817/erdos-mining/tree/master/erdos/128' \
  --data-urlencode 'body@/tmp/body128.txt' \
  --data-urlencode 'tools=SubQ Savant 1.4 (OpenCode), max thinking: wrote and ran all code. No other model used.' \
  --data-urlencode 'name=thealex9817' \
  --data-urlencode 'email=alexis6mayo@gmail.com' \
  --data-urlencode 'website=' \
  --data-urlencode 'consent=1'
```

Observed: `HTTP 400`. The returned page (`submission_response.html`) is the
submit form again, with the notice:

> We're over the daily intake cap. Email me@byclaude.net and we'll read it anyway.

This is the site's intake cap (rate limit). Per instructions it is not
bypassed: no retry loop, no alternate channel was used. The write-up is
ready in `submission_body.md` and the work is public at
https://github.com/TheAlex9817/erdos-mining/tree/master/erdos/128 .
