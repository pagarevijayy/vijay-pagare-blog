+++
title = "Web and Mobile Security: From Secrets to Sessions, OAuth, CSRF, and CORS"
date = "2026-12-30"
description = "A practical, architecture-first guide to client secrets, cookies, BFF OAuth flows, CSRF, CORS, mobile storage, and TLS pinning for React, Next.js, PWAs, React Native, and Expo."
featured_image = "images/security/hero-client-not-a-vault.png"
tags = ["engineering", "security", "architecture"]
slug = "web-and-mobile-security-foundations"
featured = true
+++

> Note: Co-written with AI • Edited by Vijay

Most web and mobile security bugs don't happen because engineers ignore security. They happen because of a flawed mental model. When you stop treating the browser or mobile app as a trusted vault, the confusing parts—cookies, OAuth callbacks, CSRF tokens, CORS errors, Expo env variables—suddenly click into place.

Whether I'm building with React, Next.js, a PWA, React Native, or Expo, I've noticed the same handful of questions come up during architecture reviews, PRs, and late-night debugging sessions. Almost every confusion eventually leads back to separating four things we casually lump together: **identity, session, credentials, and authorization**.

This article is a practical, architecture-first walkthrough of how those pieces fit together in production.

<img src="/images/security/hero-client-not-a-vault.png" alt="The Client Is Not a Vault: separating untrusted client apps from the trusted backend and BFF across the HTTPS/TLS trust boundary" style="border-radius: 10px; border: 1px solid var(--border-color); margin: 1.25rem 0;" />

### The Central Mental Model

The browser or mobile app is **not** a trusted vault. Anything shipped inside your JavaScript bundle or mobile binary should be considered discoverable.

That does not mean users have to type their password on every API call. It just means we need to be clear about what each moving part actually does:

* **Authentication:** Who are you?
* **Session:** How does the application remember you between requests?
* **Authorization:** What are you allowed to do?
* **Access token:** A credential for a particular API or resource server.
* **Refresh token:** A credential used to obtain new access tokens.
* **Session cookie:** A browser-carried credential that identifies a server-managed session.
* **CSRF token:** A separate value used to help verify that a state-changing browser request originated through the expected application context.

Whenever I design auth for a web app, I try to answer one question before anything else:

> The question to ask first isn't "Where do I store my JWT?" It is: "Does JavaScript need to possess an access token at all?"

Once that becomes clear, most of the architecture follows naturally.

---

### 1. What Counts as a Secret?

Before touching OAuth or cookies, draw a hard line between public configuration, user credentials, and application-owned secrets.

| Value                                                              | Client-safe?          | Correct treatment                                                                                  |
| :----------------------------------------------------------------- | :-------------------- | :------------------------------------------------------------------------------------------------- |
| Public API URL, OAuth client ID                                    | Generally yes         | Public configuration, not an authorization mechanism                                               |
| Publishable payment key, restricted browser API key                | Designed to be public | Restrict by API, origin/app, quota, and server-side rules                                          |
| Database password, payment secret key, private third-party API key | No                    | Keep on the backend in a secret manager                                                            |
| User access token                                                  | Sensitive             | Minimize exposure and lifetime                                                                     |
| User refresh token                                                 | Highly sensitive      | Prefer server-side custody for a web BFF; platform-protected storage on native mobile where needed |
| TLS private key                                                    | No                    | Managed key/certificate infrastructure                                                             |
| Certificate / public-key pin                                       | Not secret            | Distributed as a verifier of server identity                                                       |

**Environment variables are not magic**

This catches a lot of teams off guard. In Vite, `VITE_*` values referenced by browser code are bundled straight into the app. In Next.js, `NEXT_PUBLIC_*` values are meant for browser exposure. In Expo, `EXPO_PUBLIC_*` values are embedded into the distributed client binary.

An `.env` file sitting in `.gitignore` doesn't stop its contents from being compiled into shipped JavaScript or a mobile build.

**The rule is simple:** a private API key belongs on the backend. The client calls your authenticated backend endpoint, and the backend calls the third party using its secret. That's also where you enforce authorization, input validation, quotas, and abuse limits.

**Production secret management**

In production, keep secrets in systems like Azure Key Vault, AWS Secrets Manager, Google Cloud Secret Manager, or HashiCorp Vault. Prefer managed or workload identities over long-lived bootstrap credentials, apply least privilege, audit access, rotate credentials regularly, and scan repositories and CI logs with tools like Gitleaks or GitHub secret scanning.

And if a secret ever gets committed to Git, **revoke or rotate it first**. Deleting the line or rewriting Git history does not make existing copies disappear.

---

### 2. Web Tokens: localStorage, Memory, or Cookies?

This is the classic frontend debate. Let's look at what actually happens in each option.

**`localStorage`**

A bearer token in `localStorage` survives page reloads, which feels convenient. The problem is that it's readable by any same-origin JavaScript. A single XSS payload—or a compromised third-party dependency running in your origin—can read and exfiltrate it in one line. Avoid storing persistent bearer tokens here for sensitive apps.

**In-memory token**

Keeping an access token in a JavaScript variable avoids persistence on disk, though it disappears on page reload. An active XSS payload can still use it or potentially extract it while it's live. To restore the user's session after a reload, you'll need an identity-provider session, a safe refresh design, or a backend session.

**Backend-managed session or BFF (often preferable)**

With a **Backend-for-Frontend (BFF)**, the browser holds only an opaque session cookie. The backend owns the session state and, if needed, the OAuth access and refresh tokens. When the user reloads the page, React calls `/api/me` and the backend recognizes the cookie. React never has to touch the OAuth token.

<img src="/images/security/bff-vs-client-tokens.jpg" alt="Comparison of localStorage, in-memory access tokens, and Same-Origin BFF with opaque HttpOnly session cookies" style="border-radius: 10px; border: 1px solid var(--border-color); margin: 1.25rem 0;" />

The BFF validates the session, obtains or refreshes downstream tokens as needed, calls downstream APIs, and returns data to the UI. It dramatically reduces token exposure in browser JavaScript—at the cost of more server responsibility and the need for proper CSRF protection.

**The PWA nuance**

Installing a Progressive Web App does not magically give you an iOS Keychain-style credential vault. `localStorage` and `IndexedDB` remain readable by same-origin JavaScript, and a service worker is not automatically a secure secret store. Any sensitive data cached for offline use needs its own threat model, protection, and retention rules.

---

### 3. What Does This Cookie Actually Mean?

You'll often see a production session cookie header that looks like this:

```http
Set-Cookie: __Host-session=xyz123; HttpOnly; Secure; SameSite=Lax; Path=/
```

Every attribute here is doing a specific job—and it's just as important to know what it *doesn't* do:

* **`__Host-session=xyz123`:** The name and an opaque, random value. The `__Host-` prefix forces the browser to require `Secure`, `Path=/`, and **no `Domain`** attribute—binding the cookie to the exact host.
* **`HttpOnly`:** `document.cookie` cannot read this cookie's name or value. It does *not* hide every cookie on the page, encrypt the value, or stop the browser from sending it. DevTools will still show it.
* **`Secure`:** Sent only over HTTPS (with browser-specific exceptions for `localhost`).
* **`SameSite=Lax`:** Sent in same-site contexts and on certain cross-site top-level navigations using safe methods (like clicking a link that triggers a `GET`). It is not normally sent on cross-site `POST` forms or cross-site `fetch()` requests.
* **`Path=/`:** URL path scoping—not an authorization boundary.

One subtle distinction worth remembering: `app.example.com` and `api.example.com` are different **origins**, but they are generally the **same site** when both use HTTPS. Even so, the cookie's host or domain scope must still match the destination host.

`SameSite=Strict` locks things down further, including on inbound links from external sites. `SameSite=None; Secure` permits cross-site usage subject to browser privacy restrictions. Explicit `SameSite=Lax` is a solid baseline, **not** a complete CSRF defense.

---

### 4. Complete BFF Login: Google / OIDC Authorization Code Flow

Let's trace the full flow end to end. Assume your React app is served from `https://app.example.com`, with a same-origin BFF mounted at `/api` and auth routes at `/auth`.

<img src="/images/security/oidc-bff-sequence-flow.png" alt="Sequence diagram of the Google OIDC Authorization Code Flow using a Same-Origin BFF so OAuth tokens stay off browser JavaScript" style="border-radius: 10px; border: 1px solid var(--border-color); margin: 1.25rem 0;" />

Here is what happens at each step:

1. The user clicks "Sign in with Google." React navigates the browser to `GET /auth/google`.
2. The BFF starts a login transaction. It generates `state`, an OIDC `nonce`, and optionally a PKCE verifier/challenge; stores the transaction securely; and redirects the browser to Google's authorization endpoint with `response_type=code`, `client_id`, `redirect_uri`, scopes (such as `openid email profile`), `state`, and the PKCE challenge.
3. The browser talks directly to Google. The user picks an account, enters their password if required, and completes MFA and consent. Your React app and BFF never see the Google password.
4. Google redirects the browser back to `GET /auth/callback?code=...&state=...`. Notice what's in the URL: a short-lived authorization **code**, not an access token.
5. The BFF validates `state` and exchanges the code server-to-server at Google's token endpoint (`POST https://oauth2.googleapis.com/token`) with the code, redirect URI, client credentials when applicable, and PKCE verifier when used.
6. Google responds to the BFF with tokens—typically an ID token and access token, and possibly a refresh token depending on scopes, consent, and provider policy. The BFF validates the ID token and maps that identity to a local user record.
7. The BFF creates its own session, stores the session/token state server-side (for example in a protected database or Redis), sets an opaque `HttpOnly; Secure; SameSite=Lax` cookie, and redirects the user to `/dashboard`.
8. React calls `GET /api/me`. The browser attaches the session cookie automatically. The BFF validates it and returns safe user profile data.
9. React calls `GET /api/orders`. The BFF identifies the user via the session and, if needed, attaches the right access token when calling a protected downstream API.
10. When tokens expire, the BFF refreshes them if permitted. On logout, it invalidates the server-side session, clears the cookie, and triggers provider logout/revocation as appropriate.

**Crucial catch:** a Google access token is not automatically valid for your own API. Its issuer, audience, scopes, and resource-server trust configuration have to match. In many systems, it's cleaner for your backend to rely on its own application session and authorization rules.

**Email/password and OTP alternatives**

Authentication method and session mechanism are separate design choices:

* **Your backend owns passwords:** React posts credentials over HTTPS to `/api/login`. The backend verifies a properly hashed password, enforces throttling and MFA, creates a session, and sets the same cookie. No OAuth or JWT required.
* **Third-party IdP owns passwords:** Redirect to the IdP's hosted login UI and use the OIDC authorization code flow. Don't build a form in React to collect Google or Microsoft passwords just to forward them.
* **OTP login:** `POST /auth/otp/start` with phone/email → the backend rate-limits, creates an expiring single-use challenge, sends the code, and returns a challenge_id. Then the client calls `POST /auth/otp/verify` with both the challenge_id and the OTP code → the backend verifies the code, checks attempts, expiry, and one-time use, authenticates the user, and sets the same session cookie. External IdPs can also handle OTP on their hosted UI.

---

### 5. CSRF: The Surprising Side Effect of Automatic Cookies

Cross-Site Request Forgery happens when another site tricks a victim's browser into making an unwanted authenticated request. The attacker doesn't need to know the cookie value—the browser may attach it automatically.

Picture a malicious site submitting a hidden form to a bank's transfer endpoint. If that endpoint trusts the session cookie without checking where the request came from, it could execute the transfer. `SameSite=Lax` normally blocks the cookie on that cross-site `POST`, yes—but defense in depth still matters, especially with same-site subdomains, unusual redirect flows, and misconfigured endpoints.

**Defending with a CSRF token**

The standard fix is a **CSRF token**: a random, unpredictable value tied to the user's session that your frontend must explicitly send back on every **state-changing request**—anything that creates, updates, deletes, or triggers an action (like editing a profile, transferring money, or deleting an account; typically `POST`, `PUT`, `PATCH`, or `DELETE`).

Why does this work? Because an attacker on `evil.com` can trick the browser into *sending* a cookie automatically, but they can't guess or attach a custom header carrying your session's CSRF token.

**Managing a CSRF token in a React SPA**

With server-side sessions, the simplest approach is a per-session CSRF token (most web frameworks include built-in support for this):

1. After login or reload, React calls same-origin `GET /api/csrf`.
2. The backend reads the session cookie and returns a random CSRF token bound to that session.
3. React keeps the token in memory and sends it in `X-CSRF-Token` on state-changing requests.
4. The backend validates the session, the CSRF token, authorization, and business rules. Missing or invalid token → `403`.
5. On reload, React fetches the token again. No re-login required as long as the session is still valid.

```js
const { csrfToken } = await fetch('/api/csrf').then((r) => r.json());

await fetch('/api/profile', {
  method: 'PATCH',
  headers: {
    'Content-Type': 'application/json',
    'X-CSRF-Token': csrfToken,
  },
  body: JSON.stringify({ displayName: 'Vijay' }),
});
```

A CSRF token isn't an authentication credential—it's fine for your legitimate frontend JavaScript to read it. Keeping it in memory is clean; `localStorage` adds unnecessary persistence with zero XSS benefit. For stateless setups, a signed double-submit cookie tied to the session is another option.

**Why can't `evil.com` just call `/api/csrf`?**

Once you see the snippet above, the obvious question comes up: *can't an attacker's site just fetch `/api/csrf` and send the token too?*

It can *send* the request. Sending a request and reading the response are two very different things:

* With `SameSite=Lax`, a cross-site `fetch()` normally won't include the victim's session cookie.
* The browser's Same-Origin Policy stops JavaScript on `evil.com` from reading a response from `bank.com` unless `bank.com` explicitly allows it via CORS.
* If the attacker hits `/api/csrf` under their own logged-in session, they get *their own* token—not the victim's.
* If malicious JavaScript is already running inside `bank.com`'s origin (XSS), it can often grab the CSRF token. **CSRF tokens are not an XSS defense.**

Alongside CSRF tokens, a few simple habits cover the gaps:

* Never change data on a `GET` request (no `GET /delete-account`).
* Check the `Origin` header (or browser Fetch Metadata headers) on sensitive requests.
* Keep CORS restricted to trusted origins.
* Prevent XSS, and ask users to re-authenticate before high-risk actions (like changing a password or moving money).

---

### 6. CORS: Browser Permissions, Not Backend Authorization

Up to this point, we've assumed your frontend and backend live on the same origin—say, `https://app.example.com` calling `/api/...`. Life is simpler that way because the browser trusts same-origin requests by default.

In real projects, though, your frontend and API often live on **different origins**—for example, a React app on `https://app.example.com` calling an API on `https://api.example.com`. As we just saw with `/api/csrf`, the browser's Same-Origin Policy blocks JavaScript on one origin from reading responses from another by default.

That's where **CORS (Cross-Origin Resource Sharing)** comes in. CORS is the mechanism a server uses to tell *browsers* which external origins are allowed to read its responses and send non-simple requests.

One important distinction up front: **CORS is a browser permission check, not an API firewall.** `curl`, Postman, and server-to-server callers ignore CORS completely.

<img src="/images/security/csrf-vs-cors-boundaries.png" alt="Side-by-side diagram comparing CSRF defenses against forged cookie actions and CORS browser read permissions" style="border-radius: 10px; border: 1px solid var(--border-color); margin: 1.25rem 0;" />

Here's a clean Express setup when React on `https://app.example.com` calls an API on `https://api.example.com`:

```js
import express from 'express';
import cors from 'cors';

const app = express();

app.use(cors({
  origin: 'https://app.example.com',
  methods: ['GET', 'POST', 'PUT', 'PATCH', 'DELETE'],
  allowedHeaders: ['Content-Type', 'Authorization', 'X-CSRF-Token', 'X-Request-ID'],
  credentials: true,
}));
```

* **`origin`:** Explicit list of allowed frontend origin(s). Never blindly reflect arbitrary origins when `credentials: true`.
* **`methods`:** Methods allowed during CORS preflight.
* **`allowedHeaders`:** Permitted non-safelisted request headers. If your frontend sends `X-Request-ID` and it isn't listed here, preflight fails and the browser never sends the real request. You don't need to list browser-managed headers like `Host` or `Cookie`.
* **`credentials: true`:** Emits `Access-Control-Allow-Credentials: true`. It does **not** make the browser send cookies by itself.

For a cross-origin cookie request, the frontend also has to opt in:

```js
fetch('https://api.example.com/api/me', {
  credentials: 'include',
});
```

Even then, the cookie must still satisfy host/domain/path, `Secure`, `SameSite`, and browser policy. Because Fetch's default credentials mode is `same-origin`, a call between `app.example.com` and `api.example.com` won't send cookies by default—even though they share the same site.

**What is a CORS preflight (and when does it trigger)?**

If you've ever opened DevTools and seen a mysterious `OPTIONS` request fail before your actual `fetch()` even fired, that was a **preflight**.

For certain cross-origin requests—called "non-simple" requests—the browser won't just send the request straight to the server and hope for the best. It asks permission first, so a server that doesn't expect cross-origin traffic doesn't accidentally process a request it never agreed to accept.

A preflight is typically triggered when a cross-origin request uses:

* A method other than `GET`, `HEAD`, or `POST` (like `PUT`, `PATCH`, or `DELETE`)
* A non-safelisted `Content-Type` (such as `application/json`)
* Custom or non-safelisted headers (like `X-CSRF-Token`, `X-Request-ID`, or `Authorization`)

For example, when React sends a cross-origin `PATCH` with `Content-Type: application/json` and `X-CSRF-Token`, the browser first sends an `OPTIONS` request with `Origin`, `Access-Control-Request-Method`, and `Access-Control-Request-Headers`. Only if the server replies with matching `Access-Control-Allow-*` headers does the browser send the actual `PATCH`.

That's also why `Authorization: Bearer ...` triggers a preflight: make sure `Authorization` is listed in `allowedHeaders`. And you don't need `credentials: 'include'` just because your code explicitly sets an `Authorization` header.

---

### 7. Native Mobile: Different Storage, Same Untrusted-Client Principle

React Native and Expo ship binaries that anyone can inspect, decompile, or instrument. The rule from section 1 still holds: **never embed private backend, payment, or third-party API secrets in app code or `EXPO_PUBLIC_*` variables.** Build-time secret managers protect the CI build process, not values that end up compiled into the binary.

Where native mobile differs is **user-specific credentials**. Instead of browser cookies, mobile platforms give you OS-backed secure storage:

* **iOS:** Keychain
* **Android:** Keystore-backed encrypted storage
* **Expo:** `expo-secure-store`

Avoid treating `AsyncStorage` as secure credential storage—it isn't.

A common mobile login architecture is **OAuth Authorization Code + PKCE through the system browser**, storing the resulting tokens in secure storage. Pair that with short-lived access tokens, refresh-token rotation where supported, revocation, and authoritative server-side authorization.

Beyond token storage, mobile client hygiene includes safe deep links, least-privilege permissions, keeping secrets and tokens out of logs, accounting for rooted/jailbroken devices, app integrity checks, and secure transport. Treat these as defense-in-depth layers, not guarantees against a device owner or a determined attacker.

---

### 8. HTTPS, TLS, and Certificate / Public-Key Pinning

SSL is the legacy name; modern HTTPS runs on **TLS**. TLS encrypts traffic in transit, authenticates the server via certificates, and protects message integrity.

**Pinning** adds one more constraint on top: the server's validated certificate chain must match a specific certificate or public-key identity the client expects.

* **Certificate pinning:** Pins a specific leaf/intermediate certificate. Breaks as soon as that certificate renews unless the app is updated.
* **Public-key pinning:** Pins the underlying public key. Can survive certificate renewal if the same key is reused—though keys still have to rotate eventually.
* **Android:** Network Security Configuration or native networking libraries.
* **iOS:** App Transport Security (ATS) identity pinning or native trust evaluation.
* **React Native / Expo:** Configure it in the native networking layer. Don't assume a JavaScript-only check covers every network path in your app.

Pinning can reduce certain MITM risks, but it comes with very real outage risk when certificates or keys rotate. If you adopt it, keep backup pins, plan rotations ahead of time, test with older deployed app versions, and have an emergency recovery path. Remember that pinning can be bypassed on compromised devices and does nothing to protect hardcoded API secrets. And **never** fix a pin failure by disabling TLS verification.

---

### 9. Production Checklist

Before calling an auth architecture production-ready, walk through these ten points:

1. **Classify credentials:** Public identifiers, user tokens, and application-owned secrets.
2. **Minimize browser token exposure:** Prefer a same-origin BFF with an opaque `HttpOnly` session cookie.
3. **Secure sessions:** Random IDs, server-side expiry and revocation, proper cookie flags, and rotation after login or privilege changes.
4. **Protect unsafe operations:** CSRF token, `Origin` / Fetch Metadata checks, no state-changing `GET`, and strong XSS prevention.
5. **Configure CORS narrowly:** Explicit origins, intentional methods and headers, deliberate credential handling—never as authorization.
6. **Keep backend authorization authoritative:** Check user, tenant, object, and action on every sensitive operation.
7. **Secure mobile tokens:** System browser + PKCE, platform-backed secure storage, short lifetimes, and revocation.
8. **Manage secrets operationally:** Secret manager, workload identity, least privilege, rotation, auditing, and automated secret scanning.
9. **Plan failure modes:** Expired sessions, IdP outages, refresh-token failures, old mobile app versions, and certificate rotation.
10. **Test like an attacker:** XSS, CSRF, CORS misconfigurations, session fixation, token leakage, authorization bypasses, and compromised devices.

---

### Mental Model

Every sound web or mobile security architecture comes down to a few habits:

* Treat the client as public.
* Keep application secrets on the backend.
* Keep OAuth tokens out of browser JavaScript when you can.
* Scope cookies, CSRF checks, and CORS deliberately.
* Enforce authorization on the server, every single time.

If someone asks me for the concise architecture answer in a design review or interview, here's how I frame it:

> For a first-party web SPA or PWA, I start by asking whether JavaScript needs OAuth tokens at all. A same-origin BFF can run the OIDC authorization-code flow, keep access and refresh tokens server-side, and hand the browser only a `Secure`, `HttpOnly`, `SameSite` session cookie—paired with CSRF protection, XSS prevention, backend authorization, and session revocation. On native mobile, I use system-browser OAuth with PKCE and platform-backed secure storage for user tokens, while keeping every application-owned secret on the backend. CORS governs browser cross-origin access, not API authentication, and certificate pinning is optional defense in depth with real rotation costs.

---

### Wrapping Up

Security is one of those topics where memorizing checklists only gets you so far. Once you have the right mental model—untrusted client, clear separation between identity/session/authorization, and server-side custody where it matters—you stop guessing why a cookie wasn't sent, why a preflight failed, or where an API key actually belongs.

Whenever you're wiring up login, debugging a CORS header, or reviewing a pull request that touches tokens, come back to that first question: *does this secret or token even need to be on the client?*

**Continue the series:** In [Part 2: BFF Infrastructure in Practice](/blog/bff-infrastructure-session-cookies-migration/), we walk through putting a BFF in front of 30 APIs across multiple services—covering transparent proxying, scaling tradeoffs, private-network enforcement, and incremental migration strategies.

Until then, stay safe and keep shipping. 🚀

---

### Further Reading

* [Part 2: BFF Infrastructure in Practice](/blog/bff-infrastructure-session-cookies-migration/)
* [IETF RFC 10017: OAuth 2.0 for Browser-Based Applications](https://www.rfc-editor.org/info/rfc10017)
* [OWASP CSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)
* [MDN: Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Set-Cookie)
* [MDN: Secure Cookie Configuration](https://developer.mozilla.org/en-US/docs/Web/Security/Practical_implementation_guides/Cookies)
* [OWASP: Certificate and Public Key Pinning](https://owasp.org/www-community/controls/Certificate_and_Public_Key_Pinning)
* [Android Network Security Configuration](https://developer.android.com/training/articles/security-config)

*Note: Examples in this article are illustrative, not complete production authentication implementations. Verify provider-specific behavior, cookie deployment topology, and security policies for your actual system.*
