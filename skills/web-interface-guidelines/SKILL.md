---
name: web-interface-guidelines
description: Enforceable interface rules written as MUST/SHOULD/NEVER — keyboard and focus, hit targets, mobile input sizing, forms and validation, URL as state, optimistic updates, animation, and content handling. Use when building or reviewing any web UI, form, modal, drawer, navigation flow, or interaction state.
---

# Web interface guidelines

`references/rules.md` is the rule list, vendored verbatim from
[Vercel Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines) (MIT, commit
recorded in `SOURCE.md`). Read it before writing or reviewing UI code. This file only says how to
apply it.

## Rule levels

- **MUST** — blocking. Do not ship past it. If a rule cannot be satisfied, say so and name the
  tradeoff instead of quietly ignoring it.
- **NEVER** — reject the change. A bypass needs a written reason in the code or the review thread.
- **SHOULD** — a review comment, not a gate. Skipping one is a decision, so state the reason once.

## Review protocol

1. List the rules that apply to what changed, not the whole document.
2. For a violation, quote the rule text and name the element or selector at fault.
3. Check the interaction states, not only the happy path: empty, loading, error, focus, keyboard-only,
   reduced motion, slow network, mobile viewport.
4. Verify hit targets and input font size on a real mobile viewport, not by reading CSS alone.

## Scope

Most rules are framework-agnostic. A few are React/Next-specific (`<Suspense>`, `nuqs`) — follow their
intent with the equivalent in the actual stack rather than importing the library the rule names.

This skill is the enforcement layer. `frontend-design` is the taste layer: it decides what the page
looks like, this one decides whether it is operable. A UI needs both.

## Update

The rules are vendored, not paraphrased, so a review sees the upstream wording. To refresh, replace
`references/rules.md` with the current upstream `AGENTS.md`, update the commit in `SOURCE.md`, and
re-read the diff for rules that no longer apply.
