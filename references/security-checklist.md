# Security checklist

Walk this before sign-off on any change that touches untrusted input, auth, data, or external systems. Companion to the `security` skill.

## Authentication
- [ ] Passwords hashed with bcrypt (≥12), scrypt, or argon2; never plaintext or fast hashes
- [ ] Session cookies `httpOnly`, `secure`, `sameSite` lax or strict, bounded `maxAge`
- [ ] Session secret from the environment, rotated on compromise
- [ ] Password reset tokens single-use and time-limited
- [ ] Rate limiting on login, signup, reset (about 10 per 15 min), backed by a shared store when multi-instance
- [ ] OAuth flows use PKCE and `state`

## Authorization
- [ ] Every protected endpoint checks authorization, not just authentication
- [ ] Per-resource ownership or permission check (IDOR)
- [ ] Least privilege for service accounts and roles
- [ ] Admin actions audit-logged

## Input
- [ ] All external input validated at the boundary with a schema: shape, length, enum, format
- [ ] Downstream code uses only the parsed, typed value
- [ ] SQL, NoSQL, shell, LDAP: parameterized, never string-built
- [ ] Output encoded via framework auto-escaping; raw HTML only after an allowlist sanitizer
- [ ] Uploads: MIME allowlist, size cap, content verification when it matters
- [ ] Redirect targets validated against an allowlist
- [ ] Server-side fetches of user-influenced URLs: scheme and host allowlist, all DNS records resolved and private/reserved ranges rejected (IPv4 and IPv6), no redirects
- [ ] Destructive filesystem operations: symlinks resolved, target under allowlisted root and below it, ownership evidence read first

## Data protection and privacy
- [ ] Secrets from environment; `.env*` gitignored; `.env.example` with placeholders
- [ ] No passwords, tokens, or full card numbers in logs
- [ ] Sensitive fields stripped from API responses
- [ ] HTTPS in transit; encryption at rest where required; backups encrypted
- [ ] Personal data classified; collected against a stated purpose; retention set; deletion and export work end to end including backups, caches, indexes, analytics
- [ ] No PII to analytics, ad, or LLM vendors without consent and a data-processing agreement

## Headers, CORS, errors
- [ ] CSP (from `default-src 'self'`), HSTS, X-Frame-Options, X-Content-Type-Options
- [ ] CORS explicit origin list from config; never `*` with credentials
- [ ] User-facing errors generic; stack traces and internals only in server logs

## Dependencies and supply chain
- [ ] Native audit (`npm audit`, `pip-audit`, `cargo audit`, ...) run against the committed lockfile; critical/high triaged by reachability, deferrals documented with a date
- [ ] Lockfile committed, reviewed in diffs, never hand-edited
- [ ] New dependency reviewed: need, size, maintenance, license, release age, install scripts, typosquat check
- [ ] One dependency upgrade per change, changelog read, suite green before and after
- [ ] No forced remediation applied automatically

## AI / LLM features
- [ ] Model output treated as untrusted: parsed, validated, encoded; never into `eval`, SQL, shell, `innerHTML`, file paths
- [ ] Permissions enforced in code, not in the system prompt
- [ ] Secrets, cross-tenant data, and the full system prompt kept out of the context window
- [ ] Tool permissions scoped; tool arguments validated; destructive actions confirmed
- [ ] Token, rate, and recursion limits set; RAG indexes partitioned per tenant

## OWASP Top 10 quick map
Broken access control → authz per resource. Cryptographic failures → hashing, TLS, no secrets in code. Injection → parameterize, encode. Insecure design → threat model, abuse cases. Misconfiguration → headers, CORS, generic errors. Vulnerable components → audit, review new deps. Auth failures → hashing, sessions, rate limits. Integrity failures → lockfile, signatures, verified webhooks. Logging failures → audit logs without secrets. SSRF → URL allowlist and private-range rejection.
