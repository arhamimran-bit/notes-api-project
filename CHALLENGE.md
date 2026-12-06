# Notes API Project – Build It Yourself

A 7-stage challenge for learning backend authentication. Each stage adds one idea. Don't look at the reference code in this repo until you've tried the stage yourself.

**Stack:** Python, FastAPI, SQLite, `requests` for the client. Later stages add bcrypt, PyJWT and Firebase.

**Rules**

- Write the code yourself. Look things up, but type it.
- Test the refusals, not just the happy path. A route that lets the wrong person in is broken even if it "works".
- Keep a client script (`phone.py`) that calls your API with `requests`, and grow it each stage.
- Secrets go in `.env`, never in code, never in git.

---

## Stage 1 – A notes API

**Goal:** save and read notes over HTTP.

- `POST /send` takes `{"text": "..."}` and stores it in SQLite.
- `GET /see` returns all notes.
- A client script that adds and lists notes.

**Concepts:** routes, GET vs POST, JSON bodies, Pydantic, SQL `?` placeholders.

**Done when:** you add a note from the client and see it come back.

---

## Stage 2 – Users with hashed passwords

**Goal:** accounts without ever storing a real password.

- A `users` table with a unique email and a password **hash**.
- `POST /signup` hashes with bcrypt and stores the user.
- `POST /login` checks the password against the hash.

**Done when:**
- Signing up twice with one email gives a `400`.
- A wrong email and a wrong password return the **same** `401` message.
- Nothing in the database reveals anyone's password.

---

## Stage 3 – JWT login

**Goal:** after login, return a token instead of asking for the password every time.

- `/login` returns a signed JWT (HS256) with the user's id in `sub` and an expiry in `exp`.
- The signing secret lives in `.env`.

**Done when:** you can paste your token into jwt.io, read the payload, and explain why changing it invalidates it.

---

## Stage 4 – Protected routes

**Goal:** `/see` and `/send` require a valid token.

- The client sends `Authorization: Bearer <token>`.
- The server verifies it on every request.

**Done when:** each of these gets a `401`:
- no header
- a header without `Bearer `
- a tampered token
- an expired token

---

## Stage 5 – Private notes

**Goal:** each user sees only their own notes.

- Add an `owner` column to notes.
- The owner comes from the **verified token**, never from the request body.

**Done when:** a test script signs up two users, adds a note for each, and checks neither sees the other's. Then remove the owner filter and confirm the test **fails**. A test that can't fail proves nothing.

---

## Stage 6 – Admins and a machine caller

**Goal:** two new kinds of caller.

**Admin**
- An allow-list of admin emails in `.env`.
- Admin-only routes: list all accounts, see all notes, delete an account.

**Machine**
- `GET /stats` returns user and note counts.
- No user token. It requires a shared secret in a custom header.
- Compare with `secrets.compare_digest`, not `==`.

**Done when:**
- A normal user on an admin route gets `403`; no token gets `401`.
- `/stats` with the right key → `200`; wrong or no key → `401`.
- With the key removed from `.env` and the server restarted, `/stats` refuses **everyone**, even an empty header.
- A user's JWT can't open `/stats`, and the machine key can't open user routes.

**Explain:** 401 vs 403, and why a machine gets its own credential.

---

## Stage 7 – Firebase sign-in, verified by your server

**Goal:** Firebase handles accounts and passwords. Your server only verifies tokens.

**Client**
- Sign up and sign in through the Firebase Auth REST API. Keep the `idToken`.

**Server**
- Verify the ID token yourself with PyJWT: fetch Google's public keys (JWKS), pick the key by the token's `kid`, verify with RS256.
- Check `aud` (your project ID), `iss` (Google's issuer for your project) and `exp`.
- Use the token's uid as the note owner. Your `users` table, bcrypt and `/signup` / `/login` routes go away.
- Admin check: read the email from the verified token.
- Listing or deleting users needs the Firebase Admin SDK and a service-account key. Keep that key out of git.

**Done when:**
- Two Firebase users can't see each other's notes.
- A token from your old HS256 system is rejected.
- Your server never receives a password.
- `git status` shows no `.env`, no service-account JSON and no database.

**Explain:** HS256 vs RS256, and why a valid signature isn't enough without `aud`.

---

## Stretch ideas

- Add `leeway` to token verification for clock skew.
- Per-user note numbering instead of global ids.
- Edit and delete for notes.
- Sign in with Google (needs a browser-based client).
- Replace the terminal client with a small web page.
