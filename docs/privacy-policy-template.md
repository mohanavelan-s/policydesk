# Privacy notice (DRAFT - example details, have legal counsel review before launch)

Who we are: Acme Technologies Pvt. Ltd. (fictional demo organisation), Bengaluru, India. Privacy contact: `privacy@acme.example`.

| What we collect | Why | Kept for |
| --- | --- | --- |
| Work email, role, department | Sign-in and access control | While the account exists |
| Questions (personal details masked) | Answer and improve quality | 90 days, then erased via `scripts/purge.py` |
| Tickets | Resolve your request | 180 days after closure, or erased earlier on request |
| Audit events | Security and tamper-evident trail (IDs and action names only) | 365 days |

Shared with: Configured model provider (offline by default; Gemini or OpenAI-compatible API when enabled in production) and cloud hosting provider in the organisation's approved region.
Cookie: one necessary `HttpOnly`, `SameSite=Strict`, `Secure` sign-in cookie (`session`), expiring after 30 minutes. No analytics or advertising cookies.
Your choices: download or erase your data on the **My data** page (`/api/me/data`); for complaints or DPDP requests, contact `privacy@acme.example` or the Data Protection Board of India where applicable.
