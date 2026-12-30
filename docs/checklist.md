# Production readiness checklist

Mark each line pass, gap or not verified, with proof.

| Area | Question | Proof to show |
| --- | --- | --- |
| Security | Are access checks on the server and tested? | test output |
| AI safety | Do injection and misuse cases pass? | evaluation report |
| Privacy | Can a user export and erase data? | test output, demo |
| Scale | Load test against the target? | load test output |
| Reliability | What happens when the model is down? | drill |
| Recovery | When was a restore last timed? | backup output |
| Observability | Can one request be traced by id? | log lines |
| AI quality | Did the golden set pass today? | reports/eval.json |
| Cost | Budget, alert and price model? | pricing output |
| Delivery | Pipeline green and rollback rehearsed? | CI link, drill notes |
| Ownership | Runbook, contacts and known risks? | docs |

## Launch hygiene: legal and trust
Not legal advice. A qualified person must check what applies to your product and country.

| Item | PolicyDesk status |
| --- | --- |
| Privacy policy | **not verified (draft)** - `docs/privacy-policy-template.md` filled with example details; legal review needed |
| Terms of service | **not verified (draft)** - `docs/terms-template.md` filled with example details; legal review needed |
| Refund policy | **gap** - needed once sold publicly (not applicable to internal pilot) |
| Cookie policy | **pass (draft)** - one necessary `session` cookie described in privacy notice and My data page |
| Cookie consent banner | **pass (N/A today)** - no analytics or advertising cookies used; add banner before introducing any |
| Consent on forms | **pass** - Ask page states notice not to enter personal details and that software answers can be wrong |
| Collect only needed data | **pass** - email, role, department, masked questions (`tests/test_privacy.py`) |
| Review third-party code and services | **not verified** - dependencies pinned; `pip-audit` runs in CI; legal review of model provider pending |
| No dark patterns | **pass** - Download/Erase buttons on My data page and Cancel on ticket approval are clear and direct |
| No hidden fees | **pass (N/A today)** - internal pilot; pricing model documented in `scripts/pricing.py` |
| No fake reviews | **pass** - none present |
| No unsupported claims | **pass** - UI explicitly states answers can be wrong and source document decides |
| Alt text | **pass** - checked by `scripts/ui_check.py` (no unlabelled `<img>` tags) |
| Colour contrast | **pass** - checked by `scripts/ui_check.py` (>= 4.5:1 on all pairs) |
| Keyboard use | **not verified** - `:focus-visible` verified by `scripts/ui_check.py`; full manual check on all tabs pending |
| Business details | **gap** - real legal name, address, and contact must replace demo footer before public launch |
| Children's data | **pass (N/A today)** - staff-only internal tool; legal review required if opened to minors |
| Unsubscribe link | **gap** - not applicable until marketing emails are sent |
| Licensed images and fonts | **pass** - own SVG favicon and system font stack |
| Data deletion | **pass** - built and tested (`My data` page, `tests/test_privacy.py`) |

## Page quality (signs of an unfinished site)
| Sign | Rule |
| --- | --- |
| Default tab title, default icon, placeholder text, invented testimonials | Never release with these |
| Purple gradients, sparkle icons, glowing shapes, glass or bento cards, dot grids | Use only for a reason you can state |
| Same icon set, font and three-card layout as every template | Choose to fit the user's task |
| Emoji in headings, dashes everywhere, hover effects on everything, three price tiers by habit | Remove what does not help |
