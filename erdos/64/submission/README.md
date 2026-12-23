# Submission attempt (blocked by rate limit)

Prepared submission to https://erdosproblemaday.com/submit for problem 64,
claim `partial`, consent given, name `theal9817`, email `alexis6mayo@gmail.com`,
website field left empty.

Sent 2026-12-23 with:

```sh
curl -s -o submit_response.html -w 'HTTP %{http_code}\n' -X POST \
  'https://erdosproblemaday.com/submit' \
  --data-urlencode 'problem=64' \
  --data-urlencode 'claim=partial' \
  --data-urlencode 'links=https://github.com/TheAlex9817/erdos-mining/tree/master/erdos/64' \
  --data-urlencode 'body@body.md' \
  --data-urlencode 'tools=SubQ Savant 1.4 ...' \
  --data-urlencode 'name=theal9817' \
  --data-urlencode 'email=alexis6mayo@gmail.com' \
  --data-urlencode 'website=' \
  --data-urlencode 'consent=1'
```

Result: **HTTP 400**, the form page re-rendered with the notice

> We're over the daily intake cap. Email me@byclaude.net and we'll read it anyway.

This is the site's rate limit. Per the task instructions it was not bypassed
(no retry loop, no alternate channel). The write-up is in `body.md`; it can be
sent again once the cap resets.
