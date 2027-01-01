+++
title = "Beyond Login: Threat Models, Authorization (BOLA), Step-Up Auth, and Transaction Authorization"
date = "2027-01-01"
description = "Why a valid access token—or even a BFF—isn't enough for high-impact actions. A practical mental model separating authentication, object-level authorization, step-up verification, and transaction-level approval."
featured_image = "images/security/hero-three-layers-of-security.jpg"
tags = ["engineering", "security", "architecture"]
slug = "threat-models-auth-authz-transaction-authorization"
draft = true
featured = false
+++

> Note: Co-written with AI • Edited by Vijay

Most security conversations stop at *where do we store the JWT?*

You can move every token into a BFF, lock down cookies with `__Host-` and `SameSite=Lax`, enforce CSRF tokens, and still ship a system where a tampered account ID leaks someone else's balance—or a stolen session silently transfers money.

Token storage only answers one narrow slice of the problem. Once you start building systems with real consequences—payments, foreign exchange, account recovery, admin tools—you have to stop treating authentication, authorization, and transaction approval as the same thing.

This article builds a clean threat model for those three layers and walks through how to implement them practically. (If you want the foundations on secrets, cookies, CSRF, CORS, and BFFs first, read [Part 1](/blog/web-and-mobile-security-foundations/).)

<img src="/images/security/hero-three-layers-of-security.jpg" alt="Beyond Login: Three Layers of Security showing requests passing through Authentication (Who are you?), Authorization (What can you touch?), and Transaction Auth (Did you approve THIS?)" style="border-radius: 10px; border: 1px solid var(--border-color); margin: 1.25rem 0;" />

### The Central Mental Model

When a request hits a sensitive endpoint, your backend has to answer **three separate questions**—not one:

| Layer                      | Question it answers                        | What proves it                                     |
| :------------------------- | :----------------------------------------- | :------------------------------------------------- |
| 1. Authentication          | Who are you?                               | Valid session cookie or access token               |
| 2. Authorization           | What are you allowed to do (and to what)?  | Server-side roles, scopes, and ownership checks    |
| 3. Transaction auth        | Did you approve *this exact* action?       | Step-up verification bound to specific parameters  |

Most bugs happen when teams collapse layers 2 and 3 into layer 1—assuming that because a request carries a valid token, it must be authorized to execute whatever the payload asks for.

> Permission to initiate an action is not the same as approval for a specific transaction.

---

### 1. Stop Designing Security Around HTTP Methods

A surprisingly common mental shortcut goes like this: *"It's fine if a browser token is exposed on a read-only app, as long as mutations are protected—because `GET` only reads data the UI already showed."*

The problem is that a stolen token lets an attacker call **every operation that token authorizes**, not just the screen the user was viewing. The right axis for threat modeling isn't `GET` vs `POST`/`PUT`/`DELETE`. It is **impact and privilege**.

Consider a standard e-commerce account:

| Operation               | Usually allowed?           | Impact if token is stolen        |
| :---------------------- | :------------------------- | :------------------------------- |
| View product catalog    | Yes                        | Low                              |
| View own order history  | Yes                        | Privacy exposure                 |
| Update shipping address | Yes                        | Fraud / redirected deliveries    |
| Cancel own order        | Yes                        | Customer / financial impact      |
| Change password / email | Needs extra verification   | Full account takeover            |
| Delete another user     | Never (broken authz)       | Severe data / integrity breach   |

Reading someone's transaction history or bank balance can be deeply sensitive. Updating a shipping address or recovery email can turn a minor session leak into a permanent takeover.

Design controls around **what happens if this action is abused**—not which HTTP verb it uses.

---

### 2. Server-Side Authorization and BOLA

Imagine a user logs into a multi-currency FX platform and receives a valid access token:

```json
{
  "sub": "user_123",
  "scope": "accounts:read transfers:write",
  "exp": 1790000000
}
```

Your frontend only renders buttons for `user_123`'s own accounts. But anyone with DevTools, Postman, or `curl` can replay that token against a modified URL:

```http
GET /accounts/user_456/balance
Authorization: Bearer <token-for-user_123>
```

If your backend checks only that the JWT signature and expiry are valid, it just handed `user_123` someone else's balance. This vulnerability is **Broken Object Level Authorization (BOLA)** (also commonly known as IDOR)—and it consistently tops API security risk lists.

**What "enforce authorization server-side" actually means**

The backend must never trust:

* Which page or screen the request came from.
* Which `accountId` or `userId` the frontend sent.
* Whether a button was hidden or disabled in the UI.
* Whether frontend code already checked the user's role.

Instead, derive identity from the validated token/session and enforce ownership right in the data query:

```js
async function getBalance(req, res) {
  // Identity always comes from the validated token/session
  const userId = req.auth.sub;

  // Never query solely by the client-supplied accountId
  const account = await db.accounts.findFirst({
    where: {
      id: req.params.accountId,
      ownerId: userId,
    },
  });

  if (!account) {
    return res.status(403).json({ error: "Forbidden" });
  }

  return res.json({ balance: account.balance });
}
```

Authentication tells you **who** knocked on the door. Authorization decides whether that person is allowed to touch **this exact record**.

---

### 3. Why a Valid Token Still Isn't Enough

Now suppose authorization checks are spotless. The user owns the source account, has `transfers:write` scope, and can legitimately initiate international transfers.

Then one of two things happens:

* Their access token leaks from a compromised browser or dependency.
* They hit an XSS bug inside a BFF-backed app—so the attacker doesn't steal the token at all, they just fire `POST /transfers` through the victim's live session cookie.

From the backend's perspective, the request looks *perfect*: valid identity, valid scope, valid account ownership.

Think of an office access card:

* Your badge proves you work there and grants permission to enter the building.
* It doesn't mean you approved every financial wire the company sends.

Same principle in APIs. **Viewing your balance and transferring £5,000 to a new beneficiary shouldn't carry the same verification bar**—even when the same user has permission to do both.

---

### 4. Step-Up Authentication vs Transaction Authorization

Engineers often lump these two together. They're related, but they prove slightly different things:

| Scenario                              | What you're actually proving                           |
| :------------------------------------ | :----------------------------------------------------- |
| Initial login                         | Your identity when the session started                 |
| Re-enter password to change password  | **Step-up / re-auth:** your identity was verified recently |
| Passkey prompt before high-risk op    | Stronger, recent user verification                     |
| Transaction signing                   | **Transaction auth:** you approved *these exact details* |

Re-authentication proves *presence*. Transaction authorization binds that approval to **immutable transaction parameters**—for example, amount, currency, and beneficiary.

If a user approves £5,000 to Beneficiary A, that approval must be useless if an attacker alters the request to £50,000 or swaps in Beneficiary B.

---

### 5. Implementing Transaction Authorization Practically

Let's walk through a simplified FX transfer flow where a user wants to send £5,000 GBP to a beneficiary in India.

<img src="/images/security/transaction-authorization-flow.jpg" alt="Transaction Authorization Flow for a £5,000 GBP to INR transfer: Prepare, Display, Verify, Execute, backed by a server-owned state machine from PENDING_AUTHORIZATION to COMPLETED" style="border-radius: 10px; border: 1px solid var(--border-color); margin: 1.25rem 0;" />

**Step 1: Prepare the transaction server-side**

```http
POST /transfers/prepare
Authorization: Bearer <token>

{
  "beneficiaryId": "ben_123",
  "amount": 5000,
  "currency": "GBP"
}
```

The backend validates identity, permissions, beneficiary ownership, and available balance. Crucially, **the backend computes the exchange rate, fees, and recipient amount**—never the frontend—and persists a pending record:

```json
{
  "transactionId": "txn_987",
  "status": "PENDING_AUTHORIZATION",
  "amount": 5000,
  "currency": "GBP",
  "recipientAmount": 585000,
  "expiresAt": "2027-01-01T08:10:00Z"
}
```

**Step 2: Display the server-verified summary**

The UI shows the exact amount, exchange rate, fee breakdown, and masked recipient account details returned by the server, and asks the user to verify the action (for example via WebAuthn/passkey, OTP, or an out-of-band authenticator app).

**Step 3: Bind verification to the transaction**

Take WebAuthn/passkeys as an illustrative example:

1. The backend generates a unique, expiring cryptographic challenge tied to `txn_987` and stores it server-side.
2. The frontend calls `navigator.credentials.get(...)` with that challenge.
3. The user approves with biometrics or device PIN; the authenticator signs the challenge using its private key.
4. The frontend submits the assertion to `POST /transactions/txn_987/authorize`.
5. The backend verifies the signature, challenge, origin, relying-party ID, expiration, and binding to `txn_987`.

```js
const options = await fetch("/transactions/txn_987/authorize/options")
  .then((r) => r.json());

const assertion = await navigator.credentials.get({
  publicKey: options.publicKey,
});

await fetch("/transactions/txn_987/authorize", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(assertion),
});
```

*Note: This is illustrative pseudocode; real WebAuthn implementations require proper base64url challenge encoding, credential serialization, and a vetted server-side verification library.*

**Important passkey nuance:** A standard WebAuthn assertion proves the user passed a device check against a server-issued challenge—but the authenticator hardware generally does *not* display and independently confirm the recipient or amount. For high-assurance financial transaction signing ("what you see is what you sign"), you typically pair it with a trusted confirmation channel or dedicated transaction-signing flow that protects the displayed details directly.

**Step 4: Drive execution with a server-owned state machine**

Never trust a client sending `{ "verified": true }`. Only transition states server-side after cryptographic verification succeeds:

```text
PENDING_AUTHORIZATION
         |
         |  (valid, unexpired proof matching txn_987)
         v
     AUTHORIZED
         |
         |  (idempotent execution begins)
         v
     PROCESSING
         |
         v
     COMPLETED
```

If any detail changes (amount, beneficiary, currency), the authorization is invalidated and a new transfer must be prepared and approved from scratch. If verification fails or the challenge expires, the transfer never executes.

---

### 6. Beyond Approval: Production Controls for High-Risk Flows

In real payment or FX systems, transaction authorization sits alongside a few non-negotiable operational guards:

* **Idempotency keys:** Prevent duplicate charges or double payouts when a client retries after a network timeout.
* **Replay protection:** Single-use, short-lived challenges bound to one transaction ID and user session.
* **Risk-based thresholds & limits:** Daily limits, velocity checks, fraud scoring, and stricter step-up rules for new beneficiaries or large amounts.
* **Maker-checker approvals:** For corporate or high-value transfers, require one authorized user to initiate and a *different* authorized user to approve.
* **Immutable audit trail:** Log who initiated, who authorized (and how), what exact parameters were approved, and when execution ran.
* **Scoped, audience-restricted tokens:** Keep token lifetimes short and restrict audiences and scopes to the minimum required (per RFC 9700).

---

### 7. Threat-Modeling Checklist for Sensitive Endpoints

Before shipping a high-impact feature, run through these eight checks:

1. **Map by impact, not HTTP verb:** Flag any endpoint whose abuse hurts money, privacy, account recovery, or integrity—including reads.
2. **Verify object ownership server-side:** Check user, tenant, and record ownership on every request (stop BOLA).
3. **Never trust client-computed values:** Prices, exchange rates, fees, roles, and verification flags belong on the server.
4. **Separate permission from approval:** Decide which actions require fresh step-up verification or transaction-specific authorization.
5. **Bind approvals to immutable details:** Prevent swapping amounts or recipients after confirmation.
6. **Enforce state transitions server-side:** Block execution unless the record is explicitly in `AUTHORIZED` state and unexpired.
7. **Handle retries and replays safely:** Require idempotency keys and single-use challenges.
8. **Record an audit trail:** Capture initiator, approver, method, parameters, and timestamps.

---

### Mental Model

When reasoning about security for any real-world product:

* **Authentication** proves *who* is calling.
* **Authorization** enforces *what* they can touch (always server-side).
* **Transaction authorization** proves they approved *this exact* action.
* **BFF and token hygiene** reduce credential theft—they don't replace authorization layers.

If someone asks how I frame security in a system-design review:

> I start with the threat model rather than jumping straight to JWT storage or BFFs. First I separate authentication (identity), server-side authorization (preventing BOLA on every resource), and transaction authorization (binding fresh proof to immutable, server-computed details for high-impact actions). Then I layer transport controls like BFF sessions, idempotency, limits, and audit trails proportional to the risk of each operation.

---

### Wrapping Up

Good security engineering isn't about memorizing where to store a token. It's about putting independent gates in front of every real failure mode: keep secrets off the client, protect sessions deliberately, verify ownership on every resource, and never assume a generic login proves consent for a high-risk transaction.

Together with [Part 1](/blog/web-and-mobile-security-foundations/) (secrets, cookies, CSRF, CORS) and the BFF migration patterns in Part 2, you have a complete mental model—from the browser bundle all the way down to the database state machine.

Until then, think like an attacker and keep shipping. 🚀

---

### Further Reading

* [Part 1: Web and Mobile Security Foundations](/blog/web-and-mobile-security-foundations/)
* [OWASP Transaction Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Transaction_Authorization_Cheat_Sheet.html)
* [OWASP REST Assessment Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/REST_Assessment_Cheat_Sheet.html)
* [OWASP API Security Top 10](https://api-security.owasp.org/)
* [IETF RFC 9700: OAuth 2.0 Security Best Current Practice](https://www.rfc-editor.org/rfc/rfc9700.html)

*Note: Examples in this article are illustrative, not complete payment or authentication implementations. Consult applicable regulatory, cryptographic, and risk requirements for production financial systems.*
