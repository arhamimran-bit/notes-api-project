# Notes API – Challenge
 
Build a server where users log in and keep private notes. Build it in stages and don't move on until each stage's checks pass.
 
**Setup:** a new folder with its own Python virtual environment. A FastAPI server, plus a small Python script that acts as the client ("phone").
 
This repo's code is one possible solution. Try each stage yourself before looking.
 
---
 
### Stage 1: plain notes
- One route saves a note, one route lists notes. Store them in SQLite.
- **Check:** add and read notes from your client script.
 
### Stage 2: accounts and passwords
- Sign up and log in with an email and password.
- Never store the real password.
- **Check:** open the database and confirm you can't read anyone's password. Two users with the same password must have different stored values. Find out why.
 
### Stage 3: signed tokens
- Logging in returns a token (JWT) containing the user id and an expiry, signed with a secret from an environment variable.
- **Check:** read your token's contents on jwt.io. Change one character and make sure the server rejects it.
 
### Stage 4: protected routes
- The notes routes require a token in the `Authorization` header.
- Missing, bad or expired token → 401.
- **Check:** the user id comes only from the verified token, never from the request body.
 
### Stage 5: private notes
- Every note belongs to one user. User A must never see user B's notes.
- **Check:** write a test script where A and B try to read each other's notes. Then break your server on purpose and make sure the test fails.
 
### Stage 6: admins and a machine caller
- Admin-only routes for emails on an allow-list from an environment variable. Logged in but not admin → 403. If the list is missing, nobody is admin.
- A separate script (a "machine") calls one route using a secret key in a header, not a login.
- **Check:** a normal user can't use admin routes even if they know the URL. Without the key, or with the wrong one, the machine route refuses everyone. Explain 401 vs 403, and a person vs a machine caller.
 
### Stage 7 (stretch): Firebase sign-in
- Replace your own sign-up and login with Firebase Authentication.
- Your server verifies the Firebase token itself before trusting it.
- **Check:** your server never receives a password, and a token from your old system is rejected.
 
---
 
**Rules:**
- Write the code yourself.
- Test that wrong or missing logins are refused, not just that things work when everything's right.
- Keep every secret out of git.
- Try to actually understand each stage, not just get it working.
- If it worked on the first try, you probably forgot to test the refusals.

---

> **Good luck!**