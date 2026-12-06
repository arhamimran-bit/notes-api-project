# Notes API Project

A FastAPI backend for learning authentication from the ground up: private notes per user, Firebase sign-in verified by the server itself (RS256 with Google's public keys), an admin role, and a machine API key.

Built in 7 stages. Want to build it yourself? Start with [CHALLENGE.md](CHALLENGE.md) and treat this code as the reference solution.

## What it does

- Users sign up and log in through Firebase (email + password), straight from the client.
- The server verifies Firebase ID tokens with PyJWT and Google's public keys (signature, `aud`, `iss`, `exp`).
- Each note is owned by the uid from the verified token, so users only see their own notes.
- Admins (an email allow-list) can list accounts, read all notes and delete accounts.
- A machine caller uses a shared-secret header to fetch usage stats.

## How it fits together

```
phone.py  ──► Firebase Auth        sign up / sign in → idToken
phone.py  ──► server.py            Authorization: Bearer <idToken>
server.py ──► Google public keys   verify signature (RS256), aud, iss, exp
server.py ──► Firebase Admin SDK   list / delete users (admin routes only)
machine.py ─► server.py            Machine-Secret: <key>  → /stats
```

The server never sees a password. Firebase holds the credentials; the server only checks tokens.

## Endpoints

| Method | Path | Auth | Body | Returns |
|---|---|---|---|---|
| GET | `/` | none | – | hello message |
| GET | `/see` | user token | – | your notes `[id, text]` |
| POST | `/send` | user token | `{"text": "..."}` | confirmation |
| GET | `/admin_check` | user token | – | 200 if admin, 403 if not |
| GET | `/see_all_acc` | admin token | – | every account `[uid, email]` |
| GET | `/see_all_notes` | admin token | – | every note `[owner email, text]` |
| POST | `/remove_acc` | admin token | `{"email": "..."}` | deletes the user and their notes |
| GET | `/stats` | `Machine-Secret` header | – | user and note counts |

Status codes: `401` no or bad credential, `403` valid user but not allowed, `404` account to delete not found.

## Setup

**Requires Python 3.12+** (the client uses f-strings that reuse the same quote type, which older versions reject).

1. **Install**
   ```
   python -m venv .venv
   .venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Create a Firebase project.** Enable Email/Password sign-in, add a Web app and copy its `apiKey`, and note the Project ID.
3. **Download a service account key** (Project settings → Service accounts → Generate new private key) into the project folder. It is gitignored. Never commit it.
4. **Create `.env`** from `.env.example` with real values. Generate a machine key with:
   ```
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
5. **Run the server** (restart it after editing `.env`):
   ```
   uvicorn server:app --reload
   ```
6. **Run the client** in a second terminal:
   ```
   python phone.py
   ```
   Commands: `signup`, `login`, `see`, `add`, `see_all_acc`, `see_all_notes`, `remove_acc`, `00` to quit.
7. **Run the machine caller:** `python machine.py`

## What I learned

- **HTTP and JWT:** most of what I learned was how HTTP works (methods, headers, status codes, the `Authorization: Bearer` header) and how JWTs fit into it.
- **Systems architecture:** how the pieces actually talk to each other: client, API server, Firebase and Google's key server, and why each one trusts only what it can verify.
- **Stage 1 – API basics:** routes, HTTP methods, JSON bodies with Pydantic, SQLite with `?` placeholders.
- **Stage 2 – Passwords:** never store them; store a salted bcrypt hash and compare with `checkpw`.
- **Stage 3 – JWT:** a token is `header.payload.signature`; the payload is readable by anyone, the signature is what stops tampering.
- **Stage 4 – Protected routes:** `Authorization: Bearer`, and raising `HTTPException` instead of returning errors with a 200.
- **Stage 5 – Ownership:** the owner must come from the verified token, never from the client. Wrote a test that *can* fail, and made it fail on purpose.
- **Stage 6 – Roles and machines:** 401 vs 403, an admin allow-list, a shared-secret machine key, `secrets.compare_digest` against timing attacks, refusing everyone when the server key is unset.
- **Stage 7 – Third-party identity:** HS256 (shared secret) vs RS256 (private key signs, public key verifies), JWKS and `kid`, checking `aud` and `iss`, and why a valid Google signature alone isn't enough.

## Known limitations

Deliberate shortcuts for a learning project:

- The client waits 0.5 s after login to avoid clock-skew rejections of a new token. The proper fix is `leeway` on `jwt.decode`.
- Notes are stored in plain text, so whoever runs the server can read them.
- A deleted user's token works until it expires (about 1 hour), because tokens are verified without calling Firebase.
- `/see_all_notes` errors if a note's owner was deleted directly in the Firebase console (deleting via `/remove_acc` is safe).
- `/stats` "accounts" counts users with at least one note, not every signed-up user.
- `admin_check` is both a route and a helper used by the other admin routes.
- SQLite in a single file, no migrations.

## Security checklist

- `.env`, the service-account JSON and `notes.db` are in `.gitignore`.
- Before the first commit, run `git status` and confirm none of them are listed.
- If a secret is ever committed, deleting the file is not enough. Rotate the key, because git history keeps it.
