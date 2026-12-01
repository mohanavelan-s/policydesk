# Market requirements: PolicyDesk

Every number below is marked **(measured)** if observed directly from the codebase or interviews, or **(assumed)** if it is an estimate to test during discovery and pilot runs.

## Problem
Employees spend time digging through scattered policy documents or messaging HR, IT, and Finance on chat for routine rules (such as leave, travel, or vendor payment limits). Support staff answer the same policy questions repeatedly, and informal replies can drift from the official policy text.

Currently **0 (measured)** external staff interviews have been conducted, so baseline support volume and search-time figures below are pilot hypotheses until validated with **5 (assumed)** staff interviews.

## Users
| User | Primary job | Current pain |
| --- | --- | --- |
| Employee | Find an accurate policy rule fast with a verifiable source | Searches multiple files or waits hours **(assumed)** for a chat reply |
| Support agent | Resolve unique issues instead of repeat policy questions | Answers the same routine questions daily and receives misrouted tickets |
| Administrator | Enforce access boundaries, audit usage, and control AI spend | No single view of who asked what, which docs changed, or monthly token cost |

## Alternatives, including doing nothing
| Option | Strengths | Weaknesses |
| --- | --- | --- |
| Do nothing | **0 (measured)** new engineering or hosting cost | Staff search time and inconsistent answers continue |
| Static FAQ or folder search | Low cost, predictable, no model dependency | Employees still read whole pages and search does not draft tickets |
| Off-the-shelf SaaS assistant | Fast setup | Recurring seat pricing, external data residency, harder to match custom department rules |
| Build PolicyDesk | Enforces tenant + department filters before retrieval; runs offline or with Gemini/OpenAI; supports human-approved ticketing | Build, maintenance, and model API cost |

## Intent
Give authenticated employees short, cited answers strictly from policy documents they are allowed to read, fall back to readable passages if the AI model is down, and draft helpdesk tickets only after explicit user confirmation when no policy answers the question.

## Success measures (targets to test in a pilot)
- **At least 60% (assumed)** of pilot employee questions answered with a valid document and section citation.
- **At least 30% (assumed)** drop in repeat policy questions to HR/IT/Finance after **30 days (assumed)**.
- **0 (measured on 50 golden eval cases; 0 target assumed in pilot)** answers that leak text from another organisation or restricted department.
- **95% (assumed)** of replies returned within **3 seconds (assumed)** (offline baseline measured at **11.7 ms (measured)** on **50 (measured)** eval cases across **8 (measured)** seeded documents).
- **0.75 (measured gate; 0.771 measured on 40-row holdout)** macro F1 on ticket queue routing on new wording before replacing manual triage.

## Stop conditions
Stop the rollout or rethink the product if any of the following occur:
1. **Below 40% (assumed)** correctly cited answers on real staff questions after **2 (assumed)** rounds of document cleanup and retrieval tuning.
2. **1 (measured threshold: zero tolerance)** confirmed cross-tenant or cross-department access leak that cannot be fixed and covered by a permanent regression test.
3. Monthly running cost (API tokens + hosting) exceeds the estimated value of staff time saved over **2 (assumed)** consecutive months.
4. Staff ignore cited answers and still message support at the same rate after **30 days (assumed)**.

## Top failure risks and cheap tests
| Failure risk | Cheap test before building more |
| --- | --- |
| Policies are outdated or contradictory, so citations quote wrong rules | Have **1 (assumed)** policy owner audit the top **8 (measured)** documents before pilot launch |
| Employees do not trust AI answers enough to act on them | Run a **5-person (assumed)** click-through check comparing raw excerpts vs. cited summaries |
| Real user ticket phrasing breaks automated routing | Collect **40 (measured holdout size)** real tickets and require macro F1 >= **0.75 (measured gate)** before enabling auto-routing |

## Interview findings log and questions (for five staff members)
Status: **0 of 5 (measured)** interviews completed; **5 (assumed)** interviews needed before pilot sign-off.
1. Tell me about the last time you looked for a company rule. What did you do?
2. How long did it take, and how did you verify the answer was current?
3. When would you trust an automatic answer enough not to double-check with HR/IT/Finance?
4. When there is no clear policy, what makes filing a helpdesk ticket annoying today?
