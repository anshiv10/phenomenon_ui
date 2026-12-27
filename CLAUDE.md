# CLAUDE.md — Phenomenon UI

Working agreement for any AI or human contributor touching this app.

Place a copy at the root of `frappe-bench` so it is read from every session, and run sessions from `~/frappe-bench` — not from inside `apps/phenomenon_ui` — because verifying a selector requires reading `apps/frappe` and `apps/erpnext`.

---

## 1. What this app is

A CSS-first theme layer for Frappe / ERPNext v15. It changes how the product looks. It does not change what the product does.

It must survive `bench update` without intervention. That single constraint decides most of the rules below.

---

## 2. Change classification

Every changed file carries a level. **At least 90% of files in any release must be L1.**

| Level | Meaning | Upgrade risk | Approval |
|-------|---------|--------------|----------|
| **L1** | CSS custom properties, SCSS scoped under `html[data-ph]`, the theme engine's own DOM attributes | None. Frappe never reads these. | None needed |
| **L2** | Selector-dependent CSS targeting Frappe's own class names, hooks that only add assets | Low. A class rename degrades to unstyled, never broken. | Note it in the PR |
| **L3** | Overriding a core template, monkey-patching JS, `override_whitelisted_methods`, `doctype_js` on core doctypes | Real. Upstream changes silently break or, worse, silently diverge. | **Ask the user first. Every time.** |

L3 is not forbidden. It is a decision the user makes, not one you make for them.

---

## 3. Hard rules

**Never:**
- Write a rule outside the `html[data-ph]` scope (`$ph` in `tokens/_scope.scss`). One attribute must remove the entire theme. The selector tests that the attribute is present, so the engine must only ever set it to `on` or remove it: never give it a second value such as `off`.
- Use `!important`, with exactly one exception: the `prefers-reduced-motion` block in `themes/_accessibility.scss`. If a rule is losing a specificity fight, the fix is in `base/_mapping.scss`.
- Put a hex value anywhere outside `public/scss/tokens/_palette.scss`.
- Reference an outbound URL — no webfonts, no CDN, no analytics, no telemetry. Air-gapped installs are a normal ERPNext deployment.
- Patch, wrap, subclass or `MutationObserver` a Frappe component.
- Use these hooks: `override_doctype_class`, `override_whitelisted_methods`, `doc_events` on core doctypes, `website_route_rules` that shadow core routes, `jinja` filters that replace core ones, `before_request` / `after_request`.
- Style a selector you have not read in `apps/frappe` or `apps/erpnext` source.
- Change a font size in Frappe's type scale (`--text-xs` … `--text-4xl`) globally.

**Always:**
- Prefer a variable mapping over a component rule. Ask out loud: "would a variable have done this?" and say so if one would.
- Write dark mode in the same commit as the surface it themes. Retrofitting it later costs more than doing it now.
- Keep `boot.py` inside `try/except`. A cosmetic layer must never prevent the desk from booting.

---

## 4. Architecture

```
tokens/_palette.scss   SCSS variables. Every colour and font literal, emits nothing.
tokens/_colors.scss    --ph-* colour tokens, light and dark, from the palette.
tokens/_geometry.scss  radius / density / elevation, driven by <html> attributes.
tokens/_typography.scss type scale and weights.
tokens/_web.scss       the same values under the portal scope.
base/_mapping.scss     Frappe var -> --ph-* token. The important one.
base/_shell.scss       page-level rules.
components/            generic UI: buttons, forms, cards, dialogs, tables,
                       indicators, motion.
desk/                  desk surfaces: navbar, sidebar, list, form; the accent
                       on the chrome; fit on narrow screens (layout only).
themes/                dark *rules*, accessibility, print. Imported last.
```

Outside the bundle: `install.py` seeds the standard palettes as records (and never writes Settings; nothing in it may raise), and `patches/` adds a palette that is new in a release to sites that predate it.

Two consequences of this layout worth stating outright:

- **The dark palette lives in `tokens/_colors.scss`, not `themes/_dark.scss`.** A dark theme is a token set, not a pile of overrides. Because the mapping layer reads `--ph-*` and never a literal, re-declaring the tokens re-themes every mapped Frappe variable at once. `themes/_dark.scss` is only for rules that baked in a light assumption a token cannot reach — if it starts growing, the rule that forced each addition is the bug.
- **`_palette.scss` holds every literal in the app.** Both scopes (desk and portal) read from it, so the two bundles cannot drift.
- **A variant is a token swap, never a rule swap.** Light chrome re-declares the chrome family of `--ph-*` in `tokens/_colors.scss` and reaches every surface through the mapping layer. If adding a variant ever requires editing a file in `components/` or `desk/`, the token layer has failed and that is the bug to fix.
- **Radius, elevation and the accent's four uses are fixed by the spec** (`docs/design-tokens.md`, and the Instrument Panel specification it is taken from). They are not Settings fields and must not become ones: radius encodes distance from the page, shadow is permitted only on a dismissible surface, and teal appears only on the focused control, the selected list row, the selected sidebar item and the primary action. A rule that puts teal on a heading, an icon row or a divider is a bug.

- **A tuned palette is a token swap too.** It is a complete hand-set token set for one exact triple of accent, chrome and canvas (`$ph-olive` in `tokens/_scope.scss`; Olive is the first). The engine recognises the triple, sets `data-ph-tuned` and writes no inline tokens; the stylesheet block applies. It may set any token, including the three families derivation never needed (`--ph-action*`, `--ph-chrome-accent*`, `--ph-selection*`), and it must not need a rule in `components/` or `desk/` that names it. Six places move together when one is added or changed: `_palette.scss`, `_colors.scss`, `_scope.scss`, `TUNED` in `public/js/phenomenon/palette.js`, `STANDARD_PALETTES` in `install.py`, `SETS` in `scripts/contrast_audit.py`. A tuned set bypasses derivation, so the audit is its only guard.

Contrast is measured, not asserted: `python3 scripts/contrast_audit.py` checks every pair in both modes, for the specification set and for each tuned palette, and exits non-zero on a failure. Run it after touching `_palette.scss`. Fix a failure by changing the token — never with a one-off override. The tokens the engine derives from a site's own colours have the same gate: `node scripts/palette_audit.mjs` runs `derive()` on 20,120 fixed colour sets in both modes and exits non-zero on a failure. Run it after touching `palette.js`.

**The mapping layer is the product.** Frappe paints its desk from CSS custom properties; re-pointing those properties themes every page at once, including ones nobody has opened and ones that ship in a future release. A component rule themes one surface until someone renames a class. Reach for `_mapping.scss` first, always.

Runtime configuration flows one way only:

```
Phenomenon UI Settings (Single)
  -> boot.py  -> frappe.boot.phenomenon_ui
  -> theme_engine.js -> data-* attributes on <html>
  -> SCSS reads the attributes
```

The engine writes attributes (`data-ph`, `data-ph-density`, `data-ph-tuned`). It does not write styles (beyond the inline colour tokens of a derived palette; a tuned palette gets none) and it does not touch components.

---

## 5. Verification discipline

Never invent a selector. Before styling anything:

```bash
grep -rn "standard-sidebar-item" apps/frappe/frappe/public/
```

If it does not appear in source, do not write a rule for it. If you cannot verify it, mark it `// VERIFY (Session 0):` in the file and list it in your report as unverified. An honest gap beats a confident guess.

Report format after any styling session:

- Files changed, with L1/L2/L3 for each
- Any selector you could not verify
- CSS size delta
- Whether a variable mapping would have solved it instead

---

## 6. Performance budget

| Asset | Budget |
|-------|--------|
| `phenomenon_ui.bundle.css` | ≤ 60 KB uncompressed |
| `phenomenon_ui.bundle.js` | ≤ 8 KB uncompressed |
| Webfonts | 0 |
| Outbound requests | 0 |
| Runtime DOM observers | 0 |

---

## 7. Definition of done (per milestone)

- [ ] Every selector verified against installed source, or marked unverified in the report
- [ ] Dark mode covered for every new surface
- [ ] `Enable Phenomenon UI = 0` returns the surface to *exactly* stock — no residue
- [ ] Works at 430 / 390 / 375 / 360px
- [ ] Contrast meets WCAG AA: `python3 scripts/contrast_audit.py` exits 0, and `node scripts/palette_audit.mjs` exits 0 if `palette.js` changed
- [ ] No `!important` outside the documented exception
- [ ] No hex outside `tokens/_palette.scss`
- [ ] No unscoped rule
- [ ] Asset sizes reported against budget
- [ ] ≥ 90% of changed files are L1

---

## 8. Session protocol

One milestone per session, on its own `feature/*` branch. Reconnaissance before code. Review the diff before moving on. If a diff is larger than the milestone asked for, the excess gets reverted — scope creep in a theme shows up as unexplained visual change three screens away.
