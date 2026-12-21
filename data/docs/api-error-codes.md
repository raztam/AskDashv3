# Route Planner API: Error Codes

Every error response has a JSON body `{"code": "LF-xxxx", "message": "...", "request_id": "..."}`. Give the request_id to support when you report a problem.

| Code | HTTP | Meaning | What to do |
|---|---|---|---|
| LF-4001 | 400 | Malformed JSON body | Fix the request body |
| LF-4010 | 401 | API key missing or invalid | Check the `X-API-Key` header |
| LF-4031 | 403 | Valid key, but the customer's plan doesn't include this endpoint (live re-planning needs Growth or Enterprise) | Upgrade the plan |
| LF-4040 | 404 | Route, stop or vehicle not found | Check the ID |
| LF-4090 | 409 | Route already dispatched, can't be edited | Use the re-plan endpoint instead |
| LF-4220 | 422 | More stops in one route than the plan allows (Starter 50, Growth 200, Enterprise 1,000) | Split the route |
| LF-4290 | 429 | Rate limit exceeded | Wait the number of seconds in the `Retry-After` header |
| LF-5000 | 500 | Internal error | Retry with backoff; report it if it repeats |
| LF-5030 | 503 | Planner overloaded or in maintenance | Retry after 30 seconds |

## Retries

Only retry 429, 500 and 503. Use exponential backoff starting at 1 second, at most 5 tries. Retrying any other 4xx error will never succeed.

## Webhooks

Failed webhook deliveries are retried 8 times over 24 hours. After that the webhook is disabled and the account owner gets an email.
