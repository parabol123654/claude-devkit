---
name: first-principles
description: Takes a problem apart into the constraints that are actually fixed and rebuilds the approach from them, instead of copying the usual solution. Use when the obvious solution is expensive, slow or keeps failing, when a request arrives as a ready-made solution ("add a cache", "put it in a queue") instead of a need, when a design rests on "that's how it's done", after repeated failed attempts at the same problem, or when the user asks to rethink something or reason from first principles.
license: MIT
---

# First principles

Most problems arrive already assembled: a request phrased as a solution, a convention nobody re-examined, a design copied from the last project. Improving that shape gives incremental answers. Taking it apart into the parts that are truly fixed shows the options the shape was hiding.

One or two levels deeper than the request is usually enough. Stop at a platform limit, a measured number, or a decision the user owns.

**Not for:** routine changes where the conventional approach is cheap and works. Reasoning by analogy is the right default; this costs more thinking and pays off only when the default is costly or stuck.

## Process

### 1. State the goal, not the solution

Rewrite the request as the outcome the user needs, measurable where possible.

```
REQUEST:  "Add Redis caching to the product page"
GOAL:     Product page p95 under 300 ms at current traffic
```

If you cannot state the goal from the request and the code, ask one question. The goal is the user's decision.

### 2. List every constraint and label it

```
CONSTRAINTS:
- [fact]       p95 today is 1.8 s (measured: load test, 2026-12-07)
- [fact]       Postgres is the only datastore in production
- [decision]   No new infrastructure this quarter (user)
- [assumption] The slow part is the database query      ← never measured
- [convention] Caching goes in Redis (copied from the billing service)
```

- **fact**: verified now, with a source: code, measurement, docs, a platform limit.
- **decision**: owned by the user. Challenge it at most once, with its concrete cost.
- **assumption**: believed, not verified.
- **convention**: how it is usually done here or elsewhere.

### 3. Question every assumption and convention

For each one, in order:

1. Where did it come from: a file, a person, a habit?
2. How do I know it is true? Check it now: read the code, run the measurement, read the docs. Never answer from memory.
3. If the opposite were true, what would the solution look like?
4. If I am wrong about it, what breaks and how badly?

Ask "why?" until the answer is a fact or a decision, five levels at most. Each assumption ends as a fact or is dropped. A convention whose reason no longer applies is dropped.

### 4. Rebuild from what is left

Using only facts and decisions, list two or three approaches, always including the conventional one. For each, say what it costs and which fact makes it work. Pick the smallest complete one (`CLAUDE.md` §2). The conventional approach often wins; that is fine, because now it is chosen, not inherited.

### 5. Report before building

```
GOAL: product page p95 under 300 ms
DROPPED: [assumption] the database is slow; profiling shows 1.4 s in N+1 queries from the template
APPROACHES:
1. Replace the N+1 with one joined query: ~20 lines, no new infrastructure   ← recommend
2. Redis cache: new infrastructure, breaks the no-new-infra decision, hides the N+1
→ Go with 1?
```

When the recommendation departs from what the user asked for, the user chooses before any code is written.

## Rationalizations

| Excuse | Reality |
|---|---|
| "Everyone does it this way" | Popularity shows it works somewhere, not that its constraints apply here. |
| "The user asked for X" | They asked for X to reach a goal. Name the goal, say once if a cheaper route exists, then do what they decide. |
| "No time to question everything" | Question only the assumptions the cost rides on, one or two levels deep. |
| "It's never been done" | Absence is not a constraint. Find the fact that forbids it, or there is none. |

## Red flags

- A constraint with no source
- Only one approach considered
- Questioning an assumption and answering from memory instead of checking
- Rebuilding from scratch when the conventional solution was cheap and fine
- Overriding a user decision without surfacing it

## Verification

- [ ] Goal stated as an outcome, not a solution
- [ ] Every constraint labelled; every assumption checked or dropped, with its source
- [ ] At least two approaches compared, the conventional one among them
- [ ] Any departure from the original request surfaced to the user before building
