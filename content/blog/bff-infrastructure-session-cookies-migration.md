+++
title = "BFF Infrastructure in Practice: Proxying APIs, Session Cookies, and Incremental Migration"
date = "2027-01-01"
description = "Put a BFF in front of 30 APIs without rewriting everything: transparent proxying, scaling tradeoffs, network boundaries, migration paths, and when browser tokens suffice."
featured_image = "images/security/hero-bff-transparent-proxy.jpg"
tags = ["engineering", "security", "architecture"]
slug = "bff-infrastructure-session-cookies-migration"
draft = false
featured = false
+++

> Note: Co-written with AI • Edited by Vijay

In [Part 1](/blog/web-and-mobile-security-foundations/), we covered the foundational mental model: the browser isn't a trusted vault, and a Backend-for-Frontend (BFF) lets you move OAuth tokens out of JavaScript behind an opaque `HttpOnly` session cookie.

That sounds clean on a whiteboard. Then the real architecture-review questions hit immediately:

* "We already have 30 APIs across three services using a bearer token—do we have to write 30 middleware functions?"
* "Aren't we introducing a single bottleneck?"
* "How do we migrate without rewriting login in one go?"
* "Honestly, isn't this overkill when most production SPAs keep access tokens in memory?"

This article is the practical follow-up. It walks through how a BFF actually sits in front of multiple services, how to enforce its boundary, what the migration paths genuinely look like, and when you should skip the BFF altogether.

<img src="/images/security/hero-bff-transparent-proxy.jpg" alt="BFF as a Transparent Proxy: browser sends HttpOnly session cookie and CSRF token to a horizontally scaled BFF tier with Redis, forwarding mTLS and Bearer token over a private network to internal services A, B, and C" style="border-radius: 10px; border: 1px solid var(--border-color); margin: 1.25rem 0;" />

### The Central Mental Model

A BFF is not automatically better security for every web app. It is a **server-side trust and session boundary**—and it comes with real operational cost.

Before drawing boxes, separate three things that often get blended together:

* **Token custody:** Where access and refresh tokens live (browser JavaScript vs server-side).
* **Request routing:** Whether the browser calls downstream services directly or through a thin proxy.
* **Network enforcement:** What actually stops someone from bypassing the BFF and hitting a downstream API directly.

> Don't introduce a BFF just because someone called browser tokens "bad." Decide whether your threat model justifies owning another scalable, production-critical service.

---

### 1. Do You Have to Write 30 Middleware Functions?

Short answer: **no.** You don't need 30 bespoke handlers just to keep access tokens out of JavaScript.

**Before: direct browser-to-service calls**

```text
React / Next.js (access token in memory)
  |
  |-- Authorization: Bearer <token> --> Service A (10 APIs)
  |-- Authorization: Bearer <token> --> Service B (10 APIs)
  |-- Authorization: Bearer <token> --> Service C (10 APIs)
```

Every request carries the bearer token from the browser. Your frontend API client owns the `Authorization` header and knows the URL of every upstream service.

**After: BFF as a transparent proxy**

```text
React / Next.js (no access token in JS; HttpOnly session cookie)
  |
  v
BFF (validates session, looks up token, forwards request)
  |
  |-- Authorization: Bearer <token> --> Service A (10 APIs)
  |-- Authorization: Bearer <token> --> Service B (10 APIs)
  |-- Authorization: Bearer <token> --> Service C (10 APIs)
```

It's called a **transparent proxy** because the BFF doesn't need to reshape responses, aggregate data, or add business logic. It simply receives the browser's request, swaps the session cookie for the server-side access token, forwards the request, and streams back the response.

Your frontend changes its base URL:

```js
// Before
fetch("https://service-a.example.com/api/users", {
  headers: {
    Authorization: `Bearer ${accessToken}`,
  },
});

// After
fetch("/api/service-a/users", {
  credentials: "same-origin",
});
```

And one shared handler can proxy all 30 endpoints—provided their auth and forwarding needs match:

```js
async function proxyRequest(req, res) {
  // 1. Validate the opaque session cookie
  const session = await getSession(req);
  if (!session) {
    return res.status(401).end();
  }

  // 2. Enforce CSRF checks on unsafe methods (POST/PUT/PATCH/DELETE)
  if (!isSafeMethod(req.method) && !isValidCsrf(req, session)) {
    return res.status(403).end();
  }

  // 3. Resolve strictly allowlisted upstream destination
  const target = resolveAllowedService(req.url);
  if (!target) {
    return res.status(404).end();
  }

  // 4. Retrieve the downstream access token stored server-side
  const accessToken = await getAccessToken(session);

  // 5. Forward request with server-attached bearer token
  const response = await fetch(target, {
    method: req.method,
    headers: {
      Authorization: `Bearer ${accessToken}`,
      "Content-Type": req.headers["content-type"] ?? "",
    },
    body: isSafeMethod(req.method) ? undefined : req.body,
  });

  // 6. Relay status and body
  res.status(response.status).send(await response.text());
}
```

*Note: This is illustrative pseudocode. Production proxy code needs strict URL/host allowlisting (to prevent SSRF), hop-by-hop header stripping, streaming bodies, proper `Set-Cookie` handling, timeouts, retries where safe, and consistent error mapping.*

**When you still want custom BFF routes:** Not every endpoint has to stay a dumb proxy forever. Over time, you can replace specific proxy paths with dedicated BFF endpoints when you need payload trimming, multi-service aggregation, or UI-specific authorization checks.

---

### 2. What About the Bottleneck?

Yes—putting a BFF in the request path adds an extra network hop and a central runtime dependency. That is a legitimate tradeoff.

What it does *not* mean is one physical server choking on every request:

```text
Frontend
   |
   v
Load Balancer
   |
   +--> BFF Instance 1 --+
   +--> BFF Instance 2 --+--> Shared Session / Token Store (e.g., Redis)
   +--> BFF Instance 3 --+
   |
   v
Downstream Services (A, B, C)
```

Because session and token state lives in a shared store rather than local process memory, BFF instances stay stateless and scale horizontally behind a load balancer. Downstream services continue scaling independently.

Still, a BFF is not free infrastructure. It needs capacity planning, health checks, rate limiting, observability, and circuit breakers.

| Aspect          | Direct FE → APIs                | FE → BFF → APIs                        |
| :-------------- | :------------------------------ | :------------------------------------- |
| Latency         | One fewer hop                   | Extra hop per request                  |
| Token exposure  | Accessible to browser JS        | Kept server-side                       |
| Infrastructure  | Simpler                         | Additional service + session store     |
| Scaling         | Distributed across services     | BFF tier must scale with total traffic |
| CORS            | Often required                  | Can stay same-origin                   |
| CSRF            | Lower cookie-related surface    | Must protect cookie-auth mutations     |
| Failure blast   | Services fail independently     | BFF outage impacts all frontend calls  |

**BFF vs API Gateway:** If you already run an API gateway, check whether it can terminate sessions, manage OAuth tokens securely, and inject bearer tokens before spinning up a separate service. A gateway generally owns cross-cutting edge concerns (routing, TLS, rate limiting, WAF), while a BFF is tailored to a specific frontend's session and API needs.

---

### 3. Migrating Without a Big-Bang Rewrite (Be Honest About Login)

A common review question is: *"How do we move toward a BFF incrementally without rewriting login in one go?"*

Here's the catch people gloss over: **the moment you move `/login` behind the BFF to stop returning an access token to the browser, you have changed the authentication contract immediately.** Even if the upstream auth service stays untouched, the frontend session model changes right there.

In practice, there are three honest migration strategies:

<img src="/images/security/bff-migration-strategies.jpg" alt="Comparison of three BFF migration strategies: Proxy-First, Temporary Dual-Auth, and Generic Proxy Cutover, showing when login changes and when browser tokens are isolated" style="border-radius: 10px; border: 1px solid var(--border-color); margin: 1.25rem 0;" />

**Option A: Proxy-first, auth-flip second (genuinely incremental)**

1. Keep the existing login flow and in-memory access token.
2. Deploy a thin BFF proxy and migrate API base URLs gradually—initially forwarding the browser's `Authorization` header unchanged.
3. Once all API calls flow through the BFF, switch `/login` (plus refresh and logout) to establish an `HttpOnly` session cookie and move token custody server-side.
4. Remove browser access-token handling.

*Tradeoff:* Zero big-bang login rewrite and gradual traffic migration—but **you don't get token isolation until step 3 is complete.**

**Option B: Temporary dual-auth**

During transition, the BFF's `/login` stores the token server-side *and* sets a session cookie—while temporarily returning the access token to the frontend so unmigrated legacy API calls still work without forcing two logins.

```text
FE --> BFF /login --> Auth Service (returns access + refresh tokens)
          |
          +--> Stores tokens server-side + sets HttpOnly session cookie (migrated APIs)
          +--> Temporarily returns access token in JSON (legacy direct APIs)
```

*Tradeoff:* Avoids migrating all 30 APIs on day one, but it is strictly a transitional state. The browser still holds an exposed access token, and you now maintain two auth paths until migration finishes.

**Option C: Generic proxy cutover**

Stand up the BFF with `/login` plus generic proxy routes (`/api/service-a/*`, `/api/service-b/*`, `/api/service-c/*`), move login and frontend base URLs behind it together, and leave service contracts untouched.

*Tradeoff:* Eliminates browser-exposed tokens from day one, without rewriting 30 API integrations—at the cost of moving all traffic and changing the login contract upfront.

| Strategy              | Login change upfront? | Browser token removed?    | API migration | Best fit                                 |
| :-------------------- | :-------------------- | :------------------------ | :------------ | :--------------------------------------- |
| A. Proxy-first        | No                    | At the final step         | Gradual       | Large apps needing zero-shock rollout    |
| B. Temporary dual-auth| Yes                   | After all APIs migrate    | Gradual       | Teams stuck on rigid legacy endpoints    |
| C. Generic cutover    | Yes                   | Day one                   | Gradual*      | Apps with strict token-isolation needs   |

*\*Contracts stay unchanged; only base URLs move upfront, and custom BFF shaping happens later if needed.*

The key takeaway: **you can decouple API refactoring from authentication isolation**, as long as you're upfront about *when* the browser actually stops seeing tokens.

---

### 4. Preventing the Browser from Bypassing the BFF

Suppose you migrate `/users` behind the BFF, but someone opens DevTools or `curl` and calls:

```js
fetch("https://users-service.example.com/api/users", {
  headers: { Authorization: "Bearer <stolen-token>" },
});
```

If that service is still publicly reachable and accepts the token directly, the BFF isn't your exclusive boundary. **Remember: a session cookie does not magically enforce the BFF architecture, and CORS is not an API firewall.**

To close that path, layer three controls:

1. **Network-level restriction (most important):** Put downstream services on a private network (VPC/private ingress, security groups, Kubernetes network policies, internal load balancer) so only the BFF or gateway can reach them.
2. **Service-to-service authentication:** Authenticate the BFF itself to downstream services—for example with mTLS—so services can verify the call came from trusted backend infrastructure.
3. **Downstream user-token validation:** Internal services should still validate the user's token (signature, issuer, audience, expiry, scopes) and enforce authorization. Network trust and user authorization solve different problems.

```text
Internet
   |
   v
BFF (public, validates HttpOnly session cookie + CSRF)
   |
   v  [Private network + mTLS + Bearer token]
User / Order / Payment Services (not publicly reachable)
```

---

### 5. When Are Browser Tokens Still Good Enough?

A lot of production apps keep access tokens in browser memory. That isn't automatically wrong—it's a threat-model decision.

<img src="/images/security/token-storage-spectrum.jpg" alt="Token storage spectrum comparing localStorage, in-memory tokens, HttpOnly refresh cookies with in-memory access tokens, and a full BFF across reload behavior, JS readability, XSS risk, and infrastructure cost" style="border-radius: 10px; border: 1px solid var(--border-color); margin: 1.25rem 0;" />

| Consideration          | `localStorage`          | In-memory token             | Refresh cookie + memory token | Full BFF                      |
| :--------------------- | :---------------------- | :-------------------------- | :---------------------------- | :---------------------------- |
| Survives page reload   | Yes                     | No (without silent refresh) | Yes (via `/auth/refresh`)     | Yes                           |
| Readable by JS         | Yes                     | Yes                         | Access token only             | No                            |
| Persistent XSS theft   | Until cleared/expired   | While tab is active         | Short window per refresh      | Reusable token theft blocked  |
| Infrastructure cost    | Low                     | Low                         | Low–Medium                    | Higher                        |

A few nuances worth keeping sharp:

* **`localStorage` vs memory against active XSS:** Both are readable by JavaScript running in your origin. Memory mainly reduces persistence across reloads and tabs—it does *not* stop active XSS from using or extracting a live token.
* **The middle ground (NOT a BFF):** Keep a short-lived access token in memory, and store the refresh token in an `HttpOnly; Secure; SameSite=Strict` cookie scoped tightly to `Path=/auth/refresh`. When the access token expires, the browser calls `POST /auth/refresh` with `credentials: "include"`; the server validates, rotates the refresh token (with reuse detection), updates the cookie, and returns a fresh access token. It reduces long-lived token exposure without proxying all 30 APIs—though malicious JS can still call `/auth/refresh`, so CSRF protection, rate limiting, and XSS defense still apply.
* **What about hybrid apps (sensitive + non-sensitive APIs)?** You *can* route sensitive APIs through a BFF and lower-risk ones directly with a bearer token—without necessarily juggling two access tokens in JS. Still, be careful classifying APIs purely as "non-sensitive": a profile endpoint that can update recovery email or phone number is an account-takeover vector. Often, one consistent session cookie through the BFF is simpler to reason about and audit than maintaining two auth systems side by side.

**When browser-held tokens are usually fine:** public storefronts, typical SaaS dashboards, and lower-risk SPAs—*if* you use short-lived access tokens, refresh-token rotation, strong CSP/XSS hygiene, controlled third-party scripts, and properly scoped audiences.

**When a BFF starts paying for itself:** financial, healthcare, or high-privilege apps; heavy third-party script exposure; compliance requirements around server-side credential custody; or teams that need centralized revocation and session control.

And one crucial caveat: **even a BFF does not stop XSS completely.** An attacker executing JavaScript in the victim's origin can't easily extract the underlying OAuth bearer token, but they can still trigger authenticated actions through the browser's live session cookie. Protecting high-impact operations requires more than token isolation—which is exactly what we'll tackle in the next article on authorization and transaction-level security.

---

### 6. Production Checklist Before Adding a BFF

1. **Decide if you actually need it:** Check whether short-lived in-memory tokens + rotated `HttpOnly` refresh cookies already match your risk profile.
2. **Start with a thin transparent proxy:** Avoid rewriting 30 API contracts upfront.
3. **Harden the proxy handler:** Strict upstream allowlisting (no SSRF), header stripping, timeouts, streaming, and error hygiene.
4. **Plan horizontal scaling:** Stateless BFF instances behind a load balancer, backed by a shared session store (like Redis).
5. **Lock down the cookie and mutations:** `__Host-` prefix where possible, `HttpOnly`, `Secure`, `SameSite`, plus CSRF protection (covered in [Part 1](/blog/web-and-mobile-security-foundations/)).
6. **Enforce network isolation:** Keep downstream services private; don't rely on CORS to block direct browser access.
7. **Pick an honest migration path:** Proxy-first, dual-auth, or full proxy cutover—and track when token exposure actually ends.
8. **Monitor the BFF as Tier-1 infrastructure:** Latency overhead, error rates, session-store health, and rate limits.

---

### Mental Model

When deciding how to structure your browser-to-API boundary:

* A generic proxy avoids 30 middlewares; network policy prevents bypass.
* Stateless replicas plus a shared store avoid a single-server bottleneck—at the cost of another hop and operational surface.
* Incremental BFF migration is real, but login cutover is where browser tokens actually disappear.
* Browser-held tokens aren't automatically insecure; match the architecture to the threat model.

If someone asks how I'd approach this in a design review:

> I wouldn't introduce a BFF just to hide a JWT in a low-risk SPA—short-lived in-memory access tokens paired with a rotated `HttpOnly` refresh cookie and strong XSS hygiene go a long way. When a team genuinely needs server-side token custody across dozens of APIs, I start with a stateless transparent proxy behind a load balancer, lock down downstream services on a private network (not just CORS), and choose between proxy-first migration or a clean generic-proxy cutover while being explicit about when token isolation actually takes effect.

---

### Wrapping Up

Security architecture gets much easier once you stop treating patterns like BFF as dogma and start evaluating them as boundaries with costs. Sometimes the right move is a full BFF behind private networking; sometimes it's tightening your token lifecycle and leaving 30 API routes alone.

And remember: hiding the token only solves **credential theft**. It doesn't answer whether a user is allowed to touch a specific resource—or whether they actually approved a specific high-impact action. That's what we'll unpack next in **Part 3**: threat models, Broken Object Level Authorization (BOLA), step-up authentication, and transaction authorization.

Until then, keep your boundaries clear and keep shipping. 🚀

---

### Further Reading

* [Part 1: Web and Mobile Security Foundations](/blog/web-and-mobile-security-foundations/)
* [IETF RFC 10017: OAuth 2.0 for Browser-Based Applications](https://www.rfc-editor.org/info/rfc10017)
* [IETF RFC 9700: OAuth 2.0 Security Best Current Practice](https://www.rfc-editor.org/rfc/rfc9700.html)
* [OWASP Server-Side Request Forgery (SSRF) Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)

*Note: Code snippets in this article are illustrative, not production-ready proxy or session implementations. Adapt allowlists, streaming, timeouts, CSRF validation, and network policies to your infrastructure.*
