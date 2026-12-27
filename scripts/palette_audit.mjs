#!/usr/bin/env node
/**
 * Contrast audit for the palette engine (public/js/phenomenon/palette.js).
 *
 * scripts/contrast_audit.py gates the hand-set token sets. This script gates
 * the other half: the tokens the engine derives when a site picks its own
 * colours. It runs derive() on a fixed, reproducible set of random accent,
 * chrome and canvas colours plus the awkward corners (black, white and
 * mid-grey in every slot), in light and dark, and measures every pair the
 * engine is responsible for keeping readable.
 *
 *     node scripts/palette_audit.mjs            20,000 random sets + corners
 *     node scripts/palette_audit.mjs 2000       a quicker run
 *
 * Exits non-zero if any pair is below its floor, so it can gate a release.
 * "Pick any colour" is only a promise for as long as this prints zero.
 *
 * A token the engine does not derive for a given input keeps its
 * specification value, read from tokens/_palette.scss, exactly as on a desk.
 */
import { readFileSync } from "node:fs";

const here = (path) => new URL(path, import.meta.url);

// palette.js is an ES module inside a package that does not declare itself
// one. Importing its text keeps this script independent of how the Node on
// hand treats a bare .js file.
const source = readFileSync(here("../phenomenon_ui/public/js/phenomenon/palette.js"), "utf8");
const { derive, toRgb, contrast } = await import(
	"data:text/javascript;base64," + Buffer.from(source).toString("base64")
);

const scss = readFileSync(here("../phenomenon_ui/public/scss/tokens/_palette.scss"), "utf8");
const palette = Object.fromEntries(
	[...scss.matchAll(/^\$([\w-]+):\s*(#[0-9a-fA-F]{3,8})\s*;/gm)].map((m) => [m[1], m[2]])
);

// (label, foreground token, background token, floor)
const PAIRS = [
	["text-primary / page", "text-primary", "surface-primary", 4.5],
	["text-primary / control fill", "text-primary", "surface-secondary", 4.5],
	["text-primary / card", "text-primary", "surface-raised", 4.5],
	["text-primary / disabled fill", "text-primary", "surface-base", 4.5],
	["text-primary / selected row", "text-primary", "primary-soft", 4.5],
	["text-secondary / page", "text-secondary", "surface-primary", 4.5],
	["text-secondary / control fill", "text-secondary", "surface-secondary", 4.5],
	["text-secondary / card", "text-secondary", "surface-raised", 4.5],
	["read-only value (text-secondary) / disabled fill", "text-secondary", "surface-base", 4.5],
	["text-muted / page", "text-muted", "surface-primary", 4.5],
	["text-muted / control fill", "text-muted", "surface-secondary", 4.5],
	["text-muted / card", "text-muted", "surface-raised", 4.5],
	["accent / page", "primary", "surface-primary", 4.5],
	["button label / accent", "primary-contrast", "primary", 4.5],
	["tinted button label / ground", "button-tint-ink", "button-tint", 4.5],
	["tinted button label / hover", "button-tint-ink", "button-tint-hover", 4.5],
	["Filter and Sort label (text-primary) / tinted ground", "text-primary", "button-tint", 4.5],
	["Filter and Sort label / tinted hover", "text-primary", "button-tint-hover", 4.5],
	["control edge / page", "border-strong", "surface-primary", 3.0],
	["text-on-chrome / chrome", "text-on-chrome", "surface-chrome", 4.5],
	["text-on-chrome / chrome hover (search box, side panel field)", "text-on-chrome", "surface-chrome-hover", 4.5],
	["text-on-chrome / chrome selected", "text-on-chrome", "surface-chrome-selected", 4.5],
	["on-chrome-muted / chrome", "text-on-chrome-muted", "surface-chrome", 4.5],
	["placeholder (on-chrome-muted) / chrome hover", "text-on-chrome-muted", "surface-chrome-hover", 3.0],
];

const tokens = [...new Set(PAIRS.flatMap(([, fg, bg]) => [fg, bg]))];
const specification = (suffix) =>
	Object.fromEntries(tokens.map((t) => ["--ph-" + t, palette[t + suffix]]));
const SPEC = { light: specification(""), dark: specification("-dark") };

// A fixed seed: the same colours on every run and every machine.
let seed = 20261227;
const random = () => {
	seed = (seed * 1664525 + 1013904223) >>> 0;
	return seed / 4294967296;
};
const hex = () => "#" + Math.floor(random() * 0x1000000).toString(16).padStart(6, "0");

const count = Number(process.argv[2]) || 20000;
const sets = [];
// Every second set has no canvas, which is how most sites are configured.
for (let i = 0; i < count; i++) sets.push([hex(), hex(), i % 2 ? hex() : ""]);

const GREYS = ["#000000", "#ffffff", "#808080", "#777777", "#767676", "#959595"];
for (const accent of GREYS) {
	for (const chrome of GREYS.slice(0, 4)) {
		for (const canvas of ["", "#000000", "#ffffff", "#808080", "#bababa"]) {
			sets.push([accent, chrome, canvas]);
		}
	}
}

const failures = new Map();
const worst = new Map();
let failingSets = 0;

for (const [accent, chrome, canvas] of sets) {
	let failed = false;
	for (const mode of ["light", "dark"]) {
		const vars = { ...SPEC[mode], ...derive(accent, chrome, canvas, mode === "dark") };
		for (const [label, fg, bg, floor] of PAIRS) {
			const ratio = contrast(toRgb(vars["--ph-" + fg]), toRgb(vars["--ph-" + bg]));
			const key = mode + " · " + label;
			if (!worst.has(key) || ratio < worst.get(key)) worst.set(key, ratio);
			if (ratio < floor) {
				failed = true;
				const seen = failures.get(key) || { count: 0, example: null };
				seen.count += 1;
				seen.example = seen.example || `${accent} ${chrome} ${canvas || "-"} = ${ratio.toFixed(2)}:1`;
				failures.set(key, seen);
			}
		}
	}
	if (failed) failingSets += 1;
}

console.log(`${sets.length} colour sets x 2 modes x ${PAIRS.length} pairs`);
for (const [key, ratio] of [...worst].sort()) {
	const floor = PAIRS.find(([label]) => key.endsWith(" · " + label))[3];
	console.log(`  ${ratio < floor ? "FAIL" : "PASS"}  lowest ${ratio.toFixed(2)}:1  (>= ${floor})  ${key}`);
}

console.log();
if (failingSets) {
	console.log(`PALETTE AUDIT FAILED — ${failingSets} colour sets have a pair below its floor`);
	for (const [key, { count: n, example }] of [...failures].sort()) {
		console.log(`  ${String(n).padStart(6)}  ${key}   e.g. ${example}`);
	}
	process.exit(1);
}
console.log(`PALETTE AUDIT PASSED — no pair below its floor in ${sets.length} colour sets`);
