# Smart Dine V2

A functional local-first dine-in restaurant prototype inspired by `purple-catzzz/call-agent`. Instead of extracting orders after a phone call, it separates a conversation/draft from explicit customer confirmation and routes the confirmed order to the kitchen immediately (dashboard polling every 2.5 seconds).

## Run on Windows (Python 3.10+; 3.11/3.12 recommended)

Extract the ZIP. Open PowerShell in the `smart-dine-v2` directory:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app:app --host 0.0.0.0 --port 8000
```

Open http://localhost:8000. There is no Node.js or separate frontend server required. The SQLite database is initialized automatically. To stop the server, press Ctrl+C.

Linux/macOS alternative:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app:app --host 0.0.0.0 --port 8000
```

## Five-minute demo

1. Open **Staff portal**, enter local demo PIN `1234` (change `STAFF_PIN` in `.env` before sharing). In Tables, select table 1 and open a session with 2 guests.
2. Click **Open customer view**. The new tab is the guest interface. Ask “What is Masala Dosa?”, “What's special today?”, or “Suggest food for 2 people under ₹500”. Try “Add two Masala Dosas”, review the proposed items, click Add to cart, customize, then Confirm & send to kitchen. Direct menu ordering also works.
3. Return to the staff tab, open Kitchen, and transition the order New → Accepted → Preparing → Ready → Served. The customer tracker updates automatically. Repeat for another round if desired.
4. In the customer tab, click Generate bill. The server freezes the dining session, calculates the total from served items and their original order prices, and creates a persistent bill. Open the PDF or share its link. The configured tax defaults to an illustrative 5%; configure for the actual restaurant before use.
5. In Staff → Bills, record payment **only after confirming payment externally**. The table is released. This is not a real payment gateway.
6. Separately, open Reserve on the home page and book a near-future slot. Staff → Reservations can check in the guest from 15 minutes before the booking until its end, or cancel it. Reservations use 90-minute slots, IST, and capacity-aware overlap checks.

## Use your smartphone

Find the Windows Wi-Fi IPv4 address with `ipconfig`. Set `PUBLIC_URL=http://YOUR_LAN_IP:8000` in `.env` and restart. Open the staff portal at that address, generate a dining session, and scan the displayed QR from a phone on the same Wi-Fi. Allow the Python server through Windows Firewall on private networks if necessary. Each QR is unique to a session rather than a permanently reusable table credential. Phone voice recognition often requires HTTPS; plain LAN HTTP is suitable for testing text/menu ordering, not guaranteed microphone access. Never expose the demo PIN or development server publicly.

## Enable AI and voice

- No API keys are needed for the built-in English rules-based assistant. It handles common named-menu queries, price/portion descriptions, specials, basic budget/party suggestions, order status, and simple draft orders. It is not a general-purpose LLM.
- Optionally obtain a Groq API key and set `GROQ_KEY` and a model supported by your account (`GROQ_MODEL`) in `.env`. Restart. The assistant then requests grounded JSON answers and draft items from Groq. Provider errors fall back to the local assistant. No AI output can directly place orders, reserve or settle bills.
- Voice uses the browser SpeechRecognition and SpeechSynthesis APIs, not the legacy Twilio/Deepgram/Voicebox phone pipeline. Try Chrome or Edge. Microphone permission, a supported browser/OS, network and a secure context (HTTPS or localhost) may be needed; browser speech services can process audio remotely. Review the transcript before sending. Kannada and Hindi voice options depend on browser support; multilingual natural-language responses require Groq and were not verified. Text remains available.

## Digital billing and SMS

PDF generation and sharing work locally. Sharing uses the browser share sheet or copies a link; the recipient needs network access to the server. Optional SMS: set `ENABLE_SMS=1`, `TWILIO_SID`, `TWILIO_TOKEN`, `TWILIO_NUMBER`, and a reachable HTTPS `PUBLIC_URL`. The customer explicitly enters their own phone number and consents before sending. Twilio credentials, supported destination and messaging compliance are required. A provider response means queued/accepted, not guaranteed delivered. SMS is off by default and not live-tested. Do not enable for public use until abuse controls and recipient verification are in place.

## Project structure

```
app.py                FastAPI routes, SQLite persistence, reservation engine,
                      order workflow, PDF and optional AI/SMS integrations
menu_seed.py          Original menu names/prices with illustrative metadata
static/index.html     Responsive application shell
static/style.css      Customer and staff visual design
static/app.js         Customer, booking, cart, kitchen and staff interactions
.env.example          Environment settings (never commit actual .env)
tests/test_flow.py    End-to-end API workflow tests
```

API reference: http://localhost:8000/docs

Run tests: `python -m pytest -q` (uses a temporary database, no network or paid services). `node --check static/app.js` optionally verifies JavaScript syntax if Node is installed. The supplied tests cover authenticated staff access, booking conflicts, check-in, QR generation, local assistant, draft-only behavior, unavailable items, duplicate order retries, kitchen state transitions, bill pricing snapshots, PDF generation, payment settlement and table reuse.

## Important scope and production gaps

- This is a standalone V2 source package, not an in-place GitHub commit. Repository pages were accessible, but cloning was blocked by container DNS. The existing repository was not modified. The original source described Twilio phone-based ordering; this project uses web-based dine-in ordering instead. No legacy data migration or phone reservation integration is included.
- Menu names and prices are adapted from the original repository. Descriptions, portions, ingredients, allergens, specials, prep times and table capacities are demonstration values. Restaurant staff must verify them. Never use demo data to guarantee food-allergy safety. Restaurant staff can edit key menu details, prices, availability and specials.
- The staff PIN and bearer-like session URLs are prototype authentication. Anyone with a session link can act as that table's guest while active; keep it private. In production use per-user staff roles, hashed credentials, rate limits, rotating/session-scoped access and separate bill-only share tokens, HTTPS, audit logs, database backups, privacy policies and retention controls. Avoid sharing session links beyond the table.
- Booking is via web form, not voice or telephone. Real opening hours, deposit/no-show policy and overrun handling are not implemented; a table may remain occupied beyond the reserved slot and staff must resolve conflicts. Group sizes 1–6 only. No POS integration, live inventory counts, split bills, WhatsApp API or real online payment verification. Service requests and kitchen updates use polling rather than WebSockets.
- API and JS syntax were tested here. Browser microphone, live Groq, Twilio and end-to-end graphical interaction require local testing. Browser-only assets are included; no external image downloads required.

Original project reference: https://github.com/purple-catzzz/call-agent
