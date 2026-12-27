#!/usr/bin/env python3
"""WCAG contrast audit for the Phenomenon UI palette.

Reads tokens/_palette.scss and measures every foreground/background pair the
theme actually renders — the pairs in section 04 of the Instrument Panel
spec, plus the tinted-button pairs, light and dark — computed by WCAG 2.1 relative luminance.

Every hand-set token set in the palette is audited: the specification set and
each tuned palette (see SETS). A tuned palette bypasses derivation, which is
the thing that makes "pick any colour" safe, so nothing but this script stands
between a tuned set and an unreadable desk. Add a tuned palette to SETS in the
same commit that adds it to _palette.scss.

    python3 scripts/contrast_audit.py

Exits non-zero if any pair fails, so it can gate a release.

Thresholds (WCAG 2.2 AA):
    4.5:1  body text
    3.0:1  large text, and UI component boundaries needed to identify a control

One exclusion, stated rather than hidden: --ph-border-subtle against
--ph-surface-primary is ~1.45:1 light and ~1.28:1 dark. It is a decorative row
rule that never carries meaning on its own — every boundary it draws is also
expressed by alignment or a background step. Any border that does carry
meaning (control edge, checkbox, focus) uses --ph-border-strong or
--ph-primary, both above 3:1. It is printed below for the record, not gated.
"""

import re
import sys
from pathlib import Path

PALETTE = Path(__file__).resolve().parent.parent / "phenomenon_ui/public/scss/tokens/_palette.scss"


def load_palette() -> dict[str, str]:
	text = PALETTE.read_text()
	return dict(re.findall(r"^\$([\w-]+):\s*(#[0-9a-fA-F]{3,8})\s*;", text, re.M))


def _rgb(hex_value: str) -> tuple[int, int, int]:
	h = hex_value.lstrip("#")
	if len(h) == 3:
		h = "".join(c * 2 for c in h)
	return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def _luminance(hex_value: str) -> float:
	def channel(c: float) -> float:
		c /= 255
		return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

	r, g, b = _rgb(hex_value)
	return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def ratio(a: str, b: str) -> float:
	la, lb = _luminance(a), _luminance(b)
	hi, lo = max(la, lb), min(la, lb)
	return (hi + 0.05) / (lo + 0.05)


# (label, foreground token, background token, floor) — spec section 04.
#
# Each text colour is measured on every surface it is actually drawn on, not
# only on the page. The pairs that went wrong in the field were the ones a
# page-only list leaves out: a read-only value on the disabled fill
# (surface-base, the darkest light surface) and column heads and help text on
# surface-raised (dialogs, menus, child-table headings: the lightest dark one).
PAIRS = [
	("text-primary / surface-primary", "text-primary", "surface-primary", 4.5),
	("text-primary / surface-secondary", "text-primary", "surface-secondary", 4.5),
	("text-primary / surface-base", "text-primary", "surface-base", 4.5),
	("text-primary / primary-soft", "text-primary", "primary-soft", 4.5),
	("text-secondary / surface-primary", "text-secondary", "surface-primary", 4.5),
	("read-only value (text-secondary) / surface-base", "text-secondary", "surface-base", 4.5),
	("text-muted / surface-primary", "text-muted", "surface-primary", 4.5),
	("text-muted / surface-secondary", "text-muted", "surface-secondary", 4.5),
	("text-muted / surface-raised", "text-muted", "surface-raised", 4.5),
	("primary / surface-primary", "primary", "surface-primary", 4.5),
	("primary-contrast / primary", "primary-contrast", "primary", 4.5),
	("border-strong / surface-primary", "border-strong", "surface-primary", 3.0),
	("focus frame (primary) / surface-secondary", "primary", "surface-secondary", 3.0),
	("text-on-chrome / surface-chrome", "text-on-chrome", "surface-chrome", 4.5),
	("on-chrome-muted / surface-chrome", "text-on-chrome-muted", "surface-chrome", 4.5),
	("on-chrome / chrome-selected", "text-on-chrome", "surface-chrome-selected", 4.5),
	("success / success-soft", "success", "success-soft", 4.5),
	("warning / warning-soft", "warning", "warning-soft", 4.5),
	("danger / danger-soft", "danger", "danger-soft", 4.5),
	("info / info-soft", "info", "info-soft", 4.5),
	("tinted button label / ground", "button-tint-ink", "button-tint", 4.5),
	("tinted button label / hover", "button-tint-ink", "button-tint-hover", 4.5),
	("active page size / accent", "primary-contrast", "primary", 4.5),
]

# Pairs that only a tuned palette can get wrong. In a derived palette these
# tokens are the accent itself and are already covered above.
TUNED_PAIRS = [
	("primary button label / fill", "action-contrast", "action", 4.5),
	("primary button label / fill hover", "action-contrast", "action-hover", 4.5),
	("accent on chrome (rail, focus) / chrome", "chrome-accent", "surface-chrome", 3.0),
	("accent on chrome / chrome-selected", "chrome-accent", "surface-chrome-selected", 3.0),
	("link under pointer on chrome / chrome", "chrome-accent-hover", "surface-chrome", 4.5),
	("label on chrome accent", "chrome-accent-contrast", "chrome-accent", 4.5),
	("text-primary / surface-raised", "text-primary", "surface-raised", 4.5),
	("text-secondary / surface-raised", "text-secondary", "surface-raised", 4.5),
	("selected text / selection", "selection-ink", "selection", 4.5),
]

# The dark set uses the same token names with a -dark suffix.
MODES = {"Light": "", "Dark": "-dark"}

# Token sets in _palette.scss: display name -> (variable prefix, extra pairs).
SETS = {
	"Specification": ("", []),
	"Olive (tuned)": ("olive-", TUNED_PAIRS),
}


def main() -> int:
	p = load_palette()
	failures = []
	measured = 0

	for set_name, (prefix, extra) in SETS.items():
		for mode, suffix in MODES.items():
			print(f"\n=== {set_name} · {mode} ===")
			for label, fg, bg, floor in PAIRS + extra:
				r = ratio(p[prefix + fg + suffix], p[prefix + bg + suffix])
				ok = r >= floor
				measured += 1
				print(f"  {'PASS' if ok else 'FAIL'}  {r:5.2f}:1  (>= {floor})  {label}")
				if not ok:
					failures.append(f"{set_name}, {mode}: {label} = {r:.2f}:1, needs {floor}:1")

			# Stated exclusion — informational only.
			r = ratio(p[prefix + "border-subtle" + suffix], p[prefix + "surface-primary" + suffix])
			print(f"  info  {r:5.2f}:1  (decorative, not gated)  border-subtle / surface-primary")

	print()
	if failures:
		print("CONTRAST AUDIT FAILED")
		for f in failures:
			print(f"  {f}")
		return 1

	print(f"CONTRAST AUDIT PASSED — {measured} pairs measured across {len(SETS)} token sets")
	return 0


if __name__ == "__main__":
	sys.exit(main())
