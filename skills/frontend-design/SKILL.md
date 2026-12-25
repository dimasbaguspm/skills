---
name: frontend-design
description: Use when designing or redesigning a web interface, rescuing one that reads as generated, or critiquing and refining an existing page, dashboard, or component. Produces a distinctive visual direction and checks it against templated AI defaults.
---

# Frontend design, with taste

A page does not get better by adding effects. It gets better when a stranger can tell what it is
for, what to read first, and that a person made a decision. This is an opinionated pass, not a
style library: pick a direction, hold it, cut everything that does not serve it. The brief always wins.

## 1. Read the room and pick the mode

Before any code, answer one line and move on:

> Reading this as: `<page kind>` for `<audience>`, in a `<vibe>` language, leaning toward `<family>`.

- **Signals, in order:** the requester's words, references they named, existing brand assets, then
  quiet constraints (regulated industry, accessibility-first, trust-first). Constraints beat aesthetics.
- **Ground it in the subject:** the industry, materials, and vernacular decide the visual choices.
  If the brief has no content, name one concrete subject, audience, and primary job as a proposal.
  Never invent features, claims, testimonials, or numbers.
- **Pick the surface's mode.** *Persuade* (visitor decides and acts: landing, pricing) and
  *Experience* (visitor is inside the work: portfolio, gallery) earn boldness. *Operate* (visitor
  completes a task: app, dashboard) and *Read* (docs, article) earn precision and restraint.
- **Refinement preserves; redesign replaces.** Polish keeps the incumbent identity, copy, and behavior
  outside scope; a redesign keeps product truth and function but treats the old look as
  anti-reference. Ask before replacing factual copy.
- If two readings are genuinely plausible, ask one question. Do not average them.

## 2. Commit to one direction

Write one sentence as the north star: composition, type, color, assets, and interaction all serve
it. Pick one direction and delete the others:

- **Editorial** — one type pairing, wide margins, rules as rhythm, motion only on arrival.
- **Operational** — dense, tabular numerals, one spacing scale, no decoration, everything scannable.
- **Product-confident** — one accent, one radius per role, hierarchy from weight and space, not color.
- **Expressive** — exactly one loud idea (a live demo, a big number, kinetic type) and silence around it.

Before coding, write a compact design plan: 4–6 named hex values, typefaces and roles, a layout
concept (one line + ASCII wireframe), and two or three principles that make this page specific.
Review it against the slop catalogue below: if a part reads like the default you would produce for
any similar page, revise it and say what changed and why. Then build.

Spend boldness in one place: one memorable element, everything around it quiet. Before shipping,
remove one accessory.

## 3. The slop catalogue

Current generated-design clusters. Each is legitimate when the brief or domain asks for it — the
problem is spending free choices on defaults:

| Tell | Why it reads as generated | Fix |
| --- | --- | --- |
| Warm cream `#F4F1EA` + serif display + terracotta/clay accent | the default "tasteful AI" palette | pick a palette from the subject's world, or one named hue |
| Near-black `#0B0B0B` + acid-green or vermilion accent | default "edgy tool" look | color from material or light; reserve dark for real consoles |
| Broadsheet layout: hairline rules, zero radius, dense columns | default "editorial" without a reason | keep the structure only if the content is editorial |
| Purple-to-blue gradient, glass cards, glow orbs | the default palette when nothing was chosen | one accent, flat surfaces, contrast from value |
| SaaS card kit: identical rounded cards, one radius on everything, same soft shadow, gradient washes | content chopped into a template | vary rhythm or use prose/lists; one radius per role |
| Template chrome: ALL-CAPS eyebrows, `A · B · C` meta, `WORD — fragment` labels, mono micro-labels, `→` on CTAs | decoration pretending to be structure | strip it; let headings and copy carry hierarchy |
| Three identical feature cards with icon rows | the shape of "we have three things" | write the argument as prose, or vary the layout |
| Ten type sizes, six weights; accenting one word in a headline with italic/color | no scale, so no hierarchy | four sizes, two weights; emphasis from size and space |
| Spacing values 13px, 17px, 30px | nudged by eye | one scale: 4 8 12 16 24 32 48 64 |
| Centered everything, hero with three CTAs | nothing is the primary action | one primary action; the rest are links |
| Every section fades in on scroll; hover transitions on every card | motion as wallpaper | one orchestrated moment, plus motion that answers an action |
| Emoji or stock 3D shapes as icons; invented logos/initials | placeholders standing in for a decision | one monochrome icon set, or none; real logo asset or plain name |
| "Seamless. Powerful. Effortless." | adjectives instead of claims | a number, a unit, a limit, a name |
| Dark by default with neon | the aesthetic of a tool nobody shipped | light unless the domain is a console |
| Warm cream background, high-contrast serif headline, terracotta accent | the current default of every generated page | pick the palette from the subject, not from what the last page used |
| Decorative wireframes, blobs, rules, badges, glow | texture pretending to be structure | remove, or make it functional (progress, position) |
| Numbered markers `01 / 02 / 03` on everything | fake sequence | use numbers only when the content is a sequence |
| Serif for no reason except "editorial"; accent italics everywhere | style applied by habit | pick the pairing for the subject, then hold it |

Read the same list as code review: uniform radii, gradient text, `backdrop-filter` everywhere,
`letter-spacing` on body copy, shadows on flat elements, more than two accent hues.

## 4. Craft floor

Not taste — a floor. Every item is checkable in the diff. The enforced version lives in
[`web-interface-guidelines`](../web-interface-guidelines/SKILL.md): load it beside this skill when the
work is real UI rather than a visual draft.

- **Type** — one family, or two clearly distinct. At most four sizes and two weights. Body 15–17px,
  line-height 1.5–1.7 (serif body slightly more). Headings get tight tracking; body never. Measure
  60–72ch (serif may run slightly longer). Sentence case; no all-caps labels, no eyebrow labels, no
  single-word accent tricks. Group related words visually.
- **Space** — one scale, used everywhere. Section rhythm from space, not a rule above every section.
- **Colour** — one accent, used for one job (primary action or current state). Body text at least
  4.5:1, large text 3:1, placeholders still readable. Reserve cream for visible surfaces only when
  the material calls for it; avoid preset purple and neon.
- **Structure** — rules, borders, numbering, eyebrows, dividers encode useful information or they go.
  Only use a numbered marker when the content is actually ordered.
- **Focus** — `:focus-visible` on every link, button, input, tab. Keyboard users are not an edge case.
- **Motion** — 120–240ms, `transform`/`opacity` only, `prefers-reduced-motion` removes it. One
  orchestrated moment beats scattered effects; entrance animation on every section is the default.
  A landing page may carry one scroll-driven narrative with content-gated reveals. Reduced motion
  goes straight to the result.
- **Responsive** — test 360, 768, and 1280. No horizontal overflow at any width; nothing clipped;
  tap targets at least 44px; mobile menus near 16px at native spacing.
- **States** — empty, loading, error, and success are designed, not left to framework defaults.
  An empty screen is an invitation to act; an error explains what happened and how to fix it in the
  interface's voice, never apologizes, never stays vague.
- **Assets** — original or licensed only. Real words, never lorem ipsum; label samples and proposals.
  One monochrome icon set or none. Keep illustration separate from photography; match photo lighting.
- **First screen** — for tools and dashboards, start inside the task: header compressed to one line,
  first row of content or workspace visible above the fold, no slogan and no paragraph explaining
  the page. Pair answers with evidence, edits with effects, group labels/values/units at reading
  size, and reconcile totals after filtering. For persuasive pages, make the offer and next step
  clear in three seconds with one dominant idea and at most one short paragraph.

## 5. Copy that belongs in the design

Words exist to make the page easier to understand and use. Bring the same intentionality to copy as
to spacing and color.

- Write from the end user's perspective. Name things by what users understand in plain language,
  not how the system is built: "Manage notifications", not "Webhook config".
- Active voice by default. A CTA says exactly what happens: "Save changes", not "Submit". Keep the
  same verb through the flow — a "Publish" button produces a "Published" toast.
- Sentence case, plain verbs, conversational tone, no filler. Match the brand's voice, not a
  persona's.
- Each written element does one job. No ornament, no restating the heading, no redundant helper text.
- Errors state what happened and the fix; empty states point to the first action.
- No invented claims, commands, terms, or metrics. A number, a unit, a limit, or a name beats an
  adjective.

## 6. Rescuing an existing page

Audit first. Never redesign from the prompt alone.

1. Read the real rendered page at 360 and 1280; take a baseline screenshot if the environment allows.
   If you cannot view the page, say the visual result is unverified; if you cannot run it, say the
   interaction is unverified. Do not claim either passed.
2. Classify the ask: small explicit tweak, refinement (keep identity), or redesign (replace look,
   keep product truth). Surface conflicts between the brief, `DESIGN.md`, and the code instead of
   silently picking one.
3. List what is wrong in order of damage: hierarchy, then rhythm, then color, then motion.
4. Fix the top five. Delete before adding — most rescues are subtractions: one gradient, one glow,
   two type sizes, one radius, three spacing values.
5. Build with the project's existing components, tokens, and layout conventions. Do not paste
   prototype styles wholesale or add a second UI library.
6. Keep the content, brand, and scenario unless asked otherwise. A rescue that rewrites the copy is
   a different job.

## 7. Verify before delivering

- Rendered check at 360, 768, and 1280 when browser or screenshot tooling is available. Compare the
  weakest view to the brief; batch fixes, then re-check.
- Copy check: read every button, heading, error, and empty state against section 5.
- Optional peer check: study three peers in the same category, past the opening and on phones.
  Borrow a relationship or pattern, not pixels; credit licensed work.
- CSS care: make sure element and class selectors do not cancel each other (for example section
  margins fighting `.section` padding), and no global selector leaks into unrelated components.

## 8. Pre-flight

- [ ] One-line design read and north star stated; the page matches them.
- [ ] The brief wins; the mode is right (Operate/Read restrained, Persuade/Experience bold).
- [ ] Four type sizes, two weights, one measure, sentence case, no accent tricks or eyebrows.
- [ ] One accent doing one job; contrast checked; not a default cream/terracotta or dark/neon kit.
- [ ] Decorative layers removed; one bold moment; structural devices encode real information.
- [ ] One motion moment, `transform`/`opacity` only, reduced motion honoured.
- [ ] Focus visible on every control; 360 / 768 / 1280 checked; 44px touch targets.
- [ ] Empty, loading, error, and success states exist; errors explain the fix.
- [ ] Copy: active, sentence case, outcome CTAs, consistent terms, real words, no invented claims.
- [ ] Real assets, one icon set, no logo substitution; project components/tokens used.
- [ ] Rendered page and interaction checked — or explicitly marked unverified.

## Attribution

Synthesised and rewritten for this repository from, in order of influence:

- Anthropic `frontend-design` — [anthropics/skills](https://github.com/anthropics/skills)
- `taste-skill` — [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill)
- `impeccable` — [pbakaus/impeccable](https://github.com/pbakaus/impeccable)
- `oil-ui` — [oil-oil/oil-ui](https://github.com/oil-oil/oil-ui)
- `superdesign` — [superdesigndev/superdesign-skill](https://github.com/superdesigndev/superdesign-skill)
- [Vercel Web Interface Guidelines](https://github.com/vercel-labs/web-interface-guidelines)
- [nexu-io/open-design](https://github.com/nexu-io/open-design)

The rules here are ours; the framing is theirs. Keep this section when copying the skill onward.
