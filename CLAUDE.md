# text-claude

SMS → Claude → Notion link organizer. Text any link to a Twilio number, Claude reads & summarizes it, a new row appears in Notion automatically.

## Stack
- **Twilio** — receives incoming SMS
- **Make (Integromat)** — orchestration (3-module scenario: Twilio → HTTP/Claude API → Notion)
- **Claude API** — extracts title, summary, category from the URL
- **Notion** — stores the reading list database

## Setup
See `setup.md` for the full step-by-step guide.
