# Merge queue readiness

Do not enable required merge queue for main yet. The existing `validate` check intentionally verifies exact, human-recorded provider approval using the protected PR base and real PR number. A merge_group payload does not have `pull_request` data. Merely adding a trigger would skip the catalog approval check and would be unsafe.

This maintenance change prepares the dependency-review and secret-scan checks and groups Dependabot updates. It leaves `validate.yml`, `scripts/provider-review.py`, deployment, provider proposal and existing strict branch rules untouched. Keep `validate` required and the existing up-to-date rule until an independently reviewed queue-aware catalog admission implementation verifies the exact queued change against the real approved PR, fails closed for ambiguous/multi-PR groups and passes negative security tests. Do not remove the required check to unblock the queue.
