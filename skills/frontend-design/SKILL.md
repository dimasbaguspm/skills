---
name: frontend-design
description: Design a web interface, or rescue one that reads as generated, so the page looks decided rather than produced by a template. Use for landing pages, marketing sites, dashboards, and any UI where taste matters; includes an audit-first pass for existing pages.
disable-model-invocation: true
---

# Frontend design, with taste

A page does not get better by adding effects. It gets better when a stranger can tell what it is
for, what to read first, and that a person made a decision. This skill is an opinionated pass, not
a style library: pick a direction, hold it, and cut everything that does not serve it.

## 1. Read the room, out loud

Before any code, answer one line and move on:

> Reading this as: `<page kind>` for `<audience>`, in a `<vibe>` language, leaning toward `<family>`.

Signals that decide it, in order: the audience (a procurement panel and a design-conscious consumer
want different pages), the words the requester used, references they named, brand assets that already
exist, and any quiet constraint (regulated industry, accessibility-first, trust-first) — those
constraints beat aesthetics every time.

If two readings are genuinely plausible, ask one question. Do not average them.

## 2. Commit to one direction

Pick one and delete the others. A direction is a set of decisions, not an adjective:

- **Editorial** — one type pairing, wide margins, rules as rhythm, motion only on arrival.
- **Operational** — dense, tabular numerals, one spacing scale, no decoration, everything scannable.
- **Product-confident** — one accent, one radius, one shadow; hierarchy from weight and space, not colour.
- **Expressive** — exactly one loud idea (a live demo, a big number, kinetic type) and silence around it.

The test: remove every decorative layer. If the page still says what it does and what to do next, the
direction is carrying itself. If it collapses, the decoration was the design.

## 3. The slop catalogue

The tells are consistent. Each one has a fix that costs nothing:

| Tell | Why it reads as generated | Fix |
| --- | --- | --- |
| Purple-to-blue gradient, glass cards, glow orbs | the default palette when nothing was chosen | one accent, flat surfaces, contrast from value |
| Three identical feature cards with icon rows | the shape of "we have three things" | write the argument as prose, or vary the rhythm |
| Everything `border-radius: 16px` | one radius applied indiscriminately | pick a radius per role: pill for actions, 8–12 for panels, 0–4 for inputs |
| Ten type sizes, six weights | no scale, so no hierarchy | four sizes, two weights, decide the order |
| Spacing values 13px, 17px, 30px | nudged by eye | one scale: 4 8 12 16 24 32 48 64 |
| Centred everything, hero with three CTAs | nothing is the primary action | one primary action; the rest are links |
| Every section fades in on scroll | motion as wallpaper | motion only where it explains a change |
| Emoji or stock 3D shapes as icons | placeholder standing in for a decision | one icon set, monochrome, or no icons |
| "Seamless. Powerful. Effortless." | adjectives instead of claims | a number, a unit, a limit, a name |
| Dark by default with neon | the aesthetic of a tool nobody shipped | light unless the domain is a console |
| Warm cream background, high-contrast serif headline, terracotta accent | the current default of every generated page | pick the palette from the subject, not from what the last page used |
| Decorative wireframes/blobs pinned to the viewport | texture pretending to be structure | remove, or make it functional (progress, position) |

The same list read as code review: uniform radii, gradient text, `backdrop-filter` everywhere,
`letter-spacing` on body copy, shadows on flat elements, more than two accent hues.

## 4. Craft floor

Not taste — a floor. Every item is checkable in the diff. The enforced version lives in
[`web-interface-guidelines`](../web-interface-guidelines/SKILL.md): load it beside this skill when the
work is real UI rather than a visual draft.

- **Type** — at most four sizes and two weights. Body 15–17px, line-height 1.5–1.7. Headings get the
  tight tracking; body never does.
- **Space** — one scale, used everywhere. Section rhythm from space, not from a rule above every section.
- **Measure** — 60–72ch for prose. Wider is not editorial, it is tiring.
- **Colour** — one accent, used for one job (the primary action or the current state). Body text at
  least 4.5:1, large text 3:1, placeholders still readable.
- **Focus** — `:focus-visible` on every link, button, input, tab. Keyboard users are not an edge case.
- **Motion** — 120–240ms, `transform`/`opacity` only, and `prefers-reduced-motion` removes it.
- **Responsive** — test 360, 768 and 1280. No horizontal overflow at any width; nothing clipped;
  tap targets at least 44px on touch.
- **States** — empty, loading, error and success are designed, not left to the framework default.

## 5. Rescuing an existing page

Audit first. Never redesign from the prompt alone.

1. Read the real rendered page, at 360 and 1280.
2. List what is wrong in order of damage: hierarchy, then rhythm, then colour, then motion.
3. Fix the top five. Ship. Come back for the rest — a decisive small change beats a broad cosmetic one.
4. Keep the content, the brand and the scenario unless asked otherwise. A rescue that rewrites the
   copy is a different job.
5. Delete before adding. Most rescues are subtractions: one gradient, one glow, two type sizes, one
   radius, three spacing values.

## 6. Pre-flight

- [ ] One-line design read stated, and the page matches it.
- [ ] Four type sizes, two weights, one measure.
- [ ] One accent, doing one job.
- [ ] Decorative layers removed; what is left earns its place.
- [ ] Focus visible on every control; contrast checked.
- [ ] Reduced motion honoured.
- [ ] 360 / 768 / 1280 checked, no overflow, nothing clipped.
- [ ] Empty, loading and error states exist.
- [ ] Copy has numbers where it could have adjectives.
- [ ] The page still works with images, gradients and animation switched off.

## Attribution

Synthesised and rewritten for this repository from, in order of influence:

- Anthropic `frontend-design` (via [nexu-io/open-design](https://github.com/nexu-io/open-design))
- `taste-skill` — [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill)
- `impeccable-design-polish` — [pbakaus/impeccable](https://github.com/pbakaus/impeccable)
- [Vercel Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines)

The rules here are ours; the framing is theirs. Keep this section when copying the skill onward.
