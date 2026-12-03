---
name: security
description: Hardens code against real, exploitable vulnerabilities. Use when a change accepts untrusted input, handles authentication, sessions, secrets, file uploads, server-side fetches of user URLs, personal data, or LLM output, when adding or auditing dependencies, or when asked to check a login flow or endpoint against the OWASP Top 10.
license: MIT
---

# Security

Every external input is hostile, every secret is sacred, every authorization check is mandatory. Security is a constraint on each line that touches user data, auth, or external systems, not a phase.

## Threat model first (five minutes)

1. **Map trust boundaries.** Where does untrusted data enter: HTTP requests, forms, uploads, webhooks, third-party APIs, queues, LLM output, and local values that only look internal (another process's argv or env, filenames on a shared volume, a path in a job payload). Trust follows who *wrote* a value, not which channel delivered it.
2. **Name the assets.** Credentials, PII, payment data, admin actions, money movement.
3. **Run STRIDE on each boundary:** Spoofing → authentication, signatures. Tampering → integrity checks, parameterized queries, HTTPS. Repudiation → audit logs. Information disclosure → encryption, field allowlists, generic errors. Denial of service → rate limits, size caps, timeouts. Elevation of privilege → authorization checks, least privilege.
4. **Write abuse cases next to use cases.** "How would I misuse this?" becomes the first test.

If you can't name the trust boundaries, you're not ready to secure the feature.

## Boundaries

**Always:** validate all external input at the boundary with a schema (allowlisted shape, lengths, enums); parameterize every query; encode output via the framework's auto-escaping; HTTPS everywhere; hash passwords with bcrypt (≥12 rounds), scrypt or argon2; security headers (CSP from `default-src 'self'`, HSTS, X-Frame-Options, X-Content-Type-Options); session cookies `httpOnly`, `secure`, `sameSite` lax or strict, bounded `maxAge`; run the package manager's native audit against the committed lockfile before release.

**Ask first:** new auth flows or changes to auth logic; storing new categories of sensitive data; new external integrations; CORS changes; file upload handlers; changes to rate limiting; granting roles or elevated permissions.

**Never:** commit secrets; log passwords, tokens or full card numbers; trust client-side validation as a boundary; disable security headers for convenience; `eval()` or `innerHTML` with user data; auth tokens in `localStorage`; stack traces or internals in user-facing errors; suggest disabling a security control as a "fix".

## Controls by area

- **Injection and XSS:** never build SQL, NoSQL or shell commands from strings. Raw HTML unavoidable? Allowlist sanitizer first.
- **Access control:** check *authorization* on every request, not just authentication. The user must own or be permitted on the specific resource (IDOR).
- **Headers, CORS, responses:** explicit origin list from config, never `*` with credentials. Strip `passwordHash`, reset tokens and internal fields before any response.
- **Uploads:** allowlist MIME types, cap size, verify content (magic bytes) when it matters. The extension proves nothing.
- **SSRF:** any URL the user influences (webhooks, import-from-URL, image proxy, link preview) can target internal services. Allowlist scheme and host, resolve all DNS records and reject loopback, link-local (`169.254.169.254`), private and unique-local ranges for IPv4 and IPv6, forbid redirects. For high-risk surfaces, pin the resolved IP.
- **Destructive operations on derived paths:** a delete, move or overwrite is only as safe as the value naming its target. Resolve symlinks, require the target under an allowlisted root and at least one level below it, with ownership evidence read before the operation. On refusal, log and stop; never fall back to a broader path.
- **Rate limiting:** general on the API, strict on auth (about 10 attempts per 15 minutes). With more than one process, in-memory counters silently become `max × instances`: back the limiter with a shared store.
- **Secrets:** from the environment only. `.env.example` committed with placeholders; real `.env*` gitignored. Grep the staged diff before committing. A secret that reached a remote is compromised: rotate first, then purge history.
- **Dependencies:** prefer stdlib and existing utilities; every dependency is a liability. Before adding one: does the stack already solve it, size, maintenance, known CVEs, license. Upgrade one package per change, read the changelog, let the test suite decide, review the lockfile diff. Audits only match known advisories; they don't catch a typosquat or a newly malicious package. Never run forced remediation (`npm audit fix --force`) automatically.
- **Personal data:** classify fields as you add them; collect only against a stated purpose; set retention and a working deletion path (including backups, caches, search indexes, analytics); keep PII out of telemetry and out of third-party vendors without consent and a data-processing agreement.
- **LLM features:** model output is untrusted input; never into `eval`, SQL, a shell, `innerHTML` or a file path without parsing and validation. The system prompt is not a security boundary; enforce permissions in code. Keep secrets, other tenants' data and the full system prompt out of the context window. Scope tool permissions, validate tool arguments, confirm destructive actions, cap tokens, rate and recursion depth.

The full checklist is in `${CLAUDE_PLUGIN_ROOT}/references/security-checklist.md`.

## Rationalizations

| Excuse | Reality |
|---|---|
| "Internal tool, doesn't matter" | Internal tools get compromised. Attackers pick the weakest link. |
| "We'll add security later" | Retrofitting is 10x harder. Add it now. |
| "The framework handles it" | Frameworks provide tools, not guarantees. |
| "It's just a prototype" | Prototypes become production. |
| "It's only LLM output, it's text" | That text can be a SQL statement, a script tag, or a shell command. |
| "The audit passed, so the dependency is safe" | Audits match known advisories. They don't detect a new malicious package. |
| "Collect it now, might need it later" | Data you don't hold can't be breached. "Might need" is breach scope, not a purpose. |

## Red flags

- User input reaching a query, shell, or HTML without parameterization or encoding
- Endpoints without auth or without a per-resource authorization check
- Secrets in source or history; wildcard CORS; no rate limit on login
- Server fetching user-supplied URLs with no allowlist
- A delete or overwrite whose target comes from a payload, guarded only by a shape check
- LLM output passed into a query, the DOM, a shell, or `eval`
- "Delete my account" that flips a flag while data lingers everywhere

## Verification

- [ ] Trust boundaries named; abuse cases written as tests
- [ ] All external input validated at the boundary; queries parameterized; output encoded
- [ ] Authn and authz on every protected endpoint; IDOR checked
- [ ] No secrets in code or history; headers and CORS configured; errors generic
- [ ] Rate limiting on auth, shared store if multi-instance
- [ ] Native dependency audit has no unmitigated reachable critical/high findings
- [ ] LLM output validated before use; PII classified with retention and deletion path
