# Design tokens

Phenomenon UI · Direction B · Instrument Panel · token specification v1.
Three blocks: light values, dark overrides, density variants. The SCSS source of
truth is `phenomenon_ui/public/scss/tokens/_palette.scss`; every value below is
emitted as a `--ph-*` custom property under `html[data-ph]`.

## Light (root)

```css
--ph-primary:            #0B5F68;
--ph-primary-hover:      #084E56;
--ph-primary-soft:       #DCEBED;
--ph-primary-contrast:   #FFFFFF;

--ph-surface-base:       #DDE1E6;
--ph-surface-primary:    #F7F9FA;
--ph-surface-secondary:  #EDF1F3;
--ph-surface-raised:     #FFFFFF;
--ph-surface-chrome:          #1E2A35;
--ph-surface-chrome-hover:    #2A3844;
--ph-surface-chrome-selected: #0F3D45;
--ph-chrome-edge:             #0B1219;

--ph-text-primary:       #16202B;
--ph-text-secondary:     #4A5A6B;
--ph-text-muted:         #5F6E7D;
--ph-text-inverse:       #FFFFFF;
--ph-text-on-chrome:       #DCE3EA;
--ph-text-on-chrome-muted: #93A3B2;

--ph-border-subtle:      #C9D2DA;
--ph-border-strong:      #7E8B98;

--ph-success:  #0F7A43;  --ph-success-soft: #DFF0E5;
--ph-warning:  #8A5A00;  --ph-warning-soft: #F7EBD2;
--ph-danger:   #B3261E;  --ph-danger-soft:  #F8E3E1;
--ph-info:     #1B5FA8;  --ph-info-soft:    #E1ECF8;

--ph-shadow-sm: 0 1px 2px rgba(11,20,29,.10), 0 0 0 1px rgba(11,20,29,.06);
--ph-shadow-md: 0 6px 16px rgba(11,20,29,.14), 0 0 0 1px rgba(11,20,29,.08);
--ph-shadow-lg: 0 18px 40px rgba(11,20,29,.22);

--ph-radius-sm: 3px;
--ph-radius-md: 6px;
--ph-radius-lg: 10px;

--ph-space-1: 2px;  --ph-space-2: 4px;
--ph-space-3: 8px;  --ph-space-4: 12px;
--ph-space-5: 16px; --ph-space-6: 24px;

--ph-control-height: 32px;
--ph-row-padding:    7px 12px;
--ph-section-gap:    24px;

--ph-font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Inter, system-ui, sans-serif;
--ph-font-mono: ui-monospace, "SF Mono", "Cascadia Mono", "Segoe UI Mono", "Roboto Mono", monospace;

--ph-text-xs: 11px;  --ph-text-sm: 12px;
--ph-text-md: 13px;  --ph-text-lg: 15px;
--ph-text-xl: 21px;

--ph-weight-regular:  400;
--ph-weight-medium:   500;
--ph-weight-semibold: 600;
```

## Dark overrides (`html[data-ph][data-theme='dark']`)

```css
--ph-primary:            #4FC3CE;
--ph-primary-hover:      #6FD3DC;
--ph-primary-soft:       #123840;
--ph-primary-contrast:   #06222A;

--ph-surface-base:       #0E141A;
--ph-surface-primary:    #18212B;
--ph-surface-secondary:  #202B36;
--ph-surface-raised:     #26313D;
--ph-surface-chrome:          #0A0F14;
--ph-surface-chrome-hover:    #161F28;
--ph-surface-chrome-selected: #123840;
--ph-chrome-edge:             #000000;

--ph-text-primary:       #E8EDF2;
--ph-text-secondary:     #A9B7C4;
--ph-text-muted:         #8E9DAB;
--ph-text-inverse:       #0E141A;
--ph-text-on-chrome:       #DCE3EA;
--ph-text-on-chrome-muted: #8493A1;

--ph-border-subtle:      #2C3946;
--ph-border-strong:      #5E7183;

--ph-success:  #4ED18A;  --ph-success-soft: #12301F;
--ph-warning:  #E2B44A;  --ph-warning-soft: #332810;
--ph-danger:   #FF7A70;  --ph-danger-soft:  #3A1A17;
--ph-info:     #6BB4F5;  --ph-info-soft:    #12283A;

/* shadow becomes ring: depth reads as edge here */
--ph-shadow-sm: 0 0 0 1px #2C3946;
--ph-shadow-md: 0 8px 24px rgba(0,0,0,.60), 0 0 0 1px #2C3946;
--ph-shadow-lg: 0 20px 48px rgba(0,0,0,.75), 0 0 0 1px #2C3946;
```

## Density variants (`data-ph-density`) — three tokens, nothing else

```css
/* compact */
--ph-control-height: 26px;
--ph-row-padding:    4px 10px;
--ph-section-gap:    16px;

/* comfortable — default, in root */
--ph-control-height: 32px;
--ph-row-padding:    7px 12px;
--ph-section-gap:    24px;

/* spacious */
--ph-control-height: 38px;
--ph-row-padding:    10px 14px;
--ph-section-gap:    32px;
```

Type sizes do not change with density. 13px is the floor in all three modes.

## Derived tokens (added by the app, no new hex)

The usage table names a different token for light and dark on four surfaces.
These aliases carry that switch so component rules stay to one declaration:

| Token | Light | Dark |
|---|---|---|
| `--ph-surface-canvas` | surface-primary | surface-base |
| `--ph-surface-card` | surface-raised | surface-primary |
| `--ph-surface-disabled` | surface-base | surface-base |
| `--ph-canvas-edge` | chrome-edge | border-subtle |

`--ph-surface-disabled` is the same surface in both modes since v0.8.1. It was
surface-chrome on a dark desk, which is whatever colour a site picks for its
frame: a light frame put pale boxes on a dark form. The value on it, read-only
or disabled, is `--ph-text-secondary`, not `--ph-text-muted`: it is data, and
surface-base is the darkest surface of a light ramp.

## The accent's two special jobs

Three token families that are the accent itself in every derived palette, and
that a tuned palette may set independently. Declared once in the light block as
`var()` references, so they follow the accent into dark mode and into a derived
palette without a second copy.

| Token | Default | Read by |
|---|---|---|
| `--ph-action`, `--ph-action-hover`, `--ph-action-contrast` | `--ph-primary` family | `.btn-primary`, which re-points `--ph-primary*` at them on itself (`components/_buttons.scss`) |
| `--ph-chrome-accent`, `--ph-chrome-accent-hover`, `--ph-chrome-accent-contrast` | `--ph-primary` family | the navbar and side panel, which re-point `--ph-primary*` at them for everything inside the frame (`desk/_chrome-accent.scss`) |
| `--ph-ink`, `--ph-ink-hover`, `--ph-ink-contrast` | `--ph-primary` family | panels that open from the frame (menus, search results, popovers), which take the page's accent back |

The mechanism is a re-point, not a rewrite: the rules that draw a button, a
selected rail or a focus frame still read `--ph-primary`, and never learn that
the value can differ by place. That is what keeps the accent's uses to the four
the specification allows while letting two of them carry their own colour.

## Tuned palette: Olive (`html[data-ph][data-ph-tuned='olive']`)

A complete hand-set token set for one exact combination of accent `#5b6b12`,
chrome `#2b331a` and canvas `#fbf6ec`. The engine sets `data-ph-tuned` when
Settings holds exactly those three colours and writes no inline tokens, so
these blocks apply; change one colour and the desk is derived again.

Source of truth: the `$olive-*` variables in `tokens/_palette.scss`. Emitted by
`ph-tuned-palette` in `tokens/_colors.scss`, inside `@media screen` so the print
block still wins on paper. The dark block carries three attributes because the
tuned light block ties with the specification dark block on specificity.

```css
/* light */
--ph-primary:            #5B6B12;   /* olive: links, focus, checkboxes, tabs, selected rows */
--ph-primary-hover:      #485609;
--ph-primary-soft:       #ECEFD2;
--ph-primary-contrast:   #FFFFFF;
--ph-button-tint:        #ECEFD2;
--ph-button-tint-hover:  #DFE4B9;
--ph-button-tint-ink:    #4E5D0E;

--ph-action:             #B3853A;   /* gold: the primary button fill */
--ph-action-hover:       #A67B33;
--ph-action-contrast:    #141710;
--ph-chrome-accent:          #C79A52;   /* gold on the frame */
--ph-chrome-accent-hover:    #D4AA66;
--ph-chrome-accent-contrast: #141710;

--ph-surface-base:       #E9DFCB;
--ph-surface-primary:    #FBF6EC;   /* cream page */
--ph-surface-secondary:  #F3ECDC;
--ph-surface-raised:     #FFFDF8;
--ph-surface-chrome:          #2B331A;
--ph-surface-chrome-hover:    #363F22;
--ph-surface-chrome-selected: #3C4520;
--ph-chrome-edge:             #1A2010;

--ph-text-primary:       #201C12;
--ph-text-secondary:     #575040;
--ph-text-muted:         #6B6452;
--ph-text-inverse:       #FFFDF8;
--ph-text-on-chrome:       #EFE9D8;
--ph-text-on-chrome-muted: #BAB9A1;

--ph-border-subtle:      #DFD5BF;
--ph-border-strong:      #8E846F;
--ph-canvas-edge:        var(--ph-border-subtle);   /* soft, not the dark chrome edge */

--ph-success:  #17734A;  --ph-success-soft: #DCEFE4;   /* cool emerald, never an olive link */
--ph-warning:  #9A4D08;  --ph-warning-soft: #FAE7D0;   /* burnt orange, never a gold button */
--ph-danger:   #B3261E;  --ph-danger-soft:  #F9E2DD;
--ph-info:     #1F5F9E;  --ph-info-soft:    #E0EAF4;   /* the only blue on the screen */

--ph-selection:     #EAD9B2;
--ph-selection-ink: #201C12;

--ph-shadow-sm: 0 1px 2px rgba(43,35,12,.08), 0 0 0 1px rgba(43,35,12,.06);
--ph-shadow-md: 0 6px 16px rgba(43,35,12,.12), 0 0 0 1px rgba(43,35,12,.07);
--ph-shadow-lg: 0 18px 40px rgba(43,35,12,.20);

/* dark */
--ph-primary:            #C3D64A;   /* lime takes over from olive */
--ph-primary-hover:      #D2E36A;
--ph-primary-soft:       #2B3312;
--ph-primary-contrast:   #141710;
--ph-button-tint:        #2B3312;
--ph-button-tint-hover:  #364016;
--ph-button-tint-ink:    #C3D64A;

--ph-action:             #C79A52;
--ph-action-hover:       #D4AA66;

--ph-surface-base:       #0F120A;   /* olive-black page */
--ph-surface-primary:    #181C10;
--ph-surface-secondary:  #212617;
--ph-surface-raised:     #2A301D;
--ph-surface-chrome:          #0A0C06;
--ph-surface-chrome-hover:    #161A0E;
--ph-surface-chrome-selected: #232A12;
--ph-chrome-edge:             #000000;

--ph-text-primary:       #EFEADB;
--ph-text-secondary:     #B9B5A1;
--ph-text-muted:         #9C9986;
--ph-text-inverse:       #0F120A;
--ph-text-on-chrome:       #E6E1D1;
--ph-text-on-chrome-muted: #9A9884;

--ph-border-subtle:      #2F3622;
--ph-border-strong:      #6A7155;

--ph-success:  #5DD39B;  --ph-success-soft: #13301F;
--ph-warning:  #F0A35E;  --ph-warning-soft: #3A2410;
--ph-danger:   #FF8A7E;  --ph-danger-soft:  #3D1A16;
--ph-info:     #7DB9F0;  --ph-info-soft:    #13283A;

--ph-selection:     #5C4A1F;
--ph-selection-ink: #F3EEDF;

--ph-shadow-sm: 0 0 0 1px #2F3622;
--ph-shadow-md: 0 8px 24px rgba(0,0,0,.60), 0 0 0 1px #2F3622;
--ph-shadow-lg: 0 20px 48px rgba(0,0,0,.75), 0 0 0 1px #2F3622;
```

Gold is fill only. It is never text on a light surface, where it measures
2.7:1; that is why panels that open from the frame take `--ph-ink` back.

`--ph-selection` and `--ph-selection-ink` exist only in a tuned set. A derived
palette keeps the browser's own text selection.

Two rules apply to any tuned palette and to no derived one, so that choosing a
derived palette changes no colour it had before: `::selection`
(`base/_shell.scss`), and navbar search results in body ink rather than link
colour (`desk/_chrome-accent.scss`). Both are scoped by `[data-ph-tuned]` and
name no palette.

## Size budget

`phenomenon_ui.bundle.css` is held to 60 KB (60,000 bytes). v0.8.2 is 59,105.
`phenomenon_ui.bundle.js` is held to 8 KB (8,000 bytes). v0.8.2 is 7,344.

The v0.8.0 additions cost about 7.4 KB against 6.2 KB of headroom. The
difference was paid by rewriting ten existing selector lists with `:is()`,
in files the release already touched, and by nothing else. Each rewrite is
marked in place and is exact: `:is()` takes the specificity of its most
specific argument, and every list that was rewritten had arguments of equal
specificity, so each alternative matches the same elements at the same
specificity as before. This was checked mechanically, by expanding every
`:is()` in the new stylesheet back into plain selectors and comparing selector
by selector against the old one: 430 of 449 selectors carry identical
declarations, and the other 19 are the ones this release set out to change.

v0.8.1 added 22 bytes. Its additions (the twelfth indicator colour, the two
text-colour changes) were paid for by dropping the dark copy of
`--ph-surface-disabled` and by folding the pressed and current states of a
menu item into the existing hover lists with `:is()`, on the same terms as
above.

v0.8.2 took the one large saving that was left: the scope selector. It was
`html[data-ph='on']` and is `html[data-ph]`. The engine only ever sets the
attribute to `on` or removes it, so the two select the same elements at the
same specificity (0,1,1); the selector is in every rule and is three bytes
shorter each time, about 1.4 KB in all. The change was checked by rewriting
that one test in the v0.8.1 stylesheet and comparing: the result is byte for
byte the v0.8.2 stylesheet before its new rules were added. The first hard
rule of `CLAUDE.md` names the selector and was updated with it, and so was
the one condition that keeps the shorter form safe: the attribute must never
be given a second value.

With the four layout repairs of v0.8.2 added, the bundle is 59,105 bytes
(v0.8.1 was 59,962) and 895 are left.

## Light chrome (`data-ph-chrome='light'`) — the one offered deviation

Re-points only the chrome family at surfaces the content already uses:
chrome → surface-raised, chrome-hover → surface-secondary,
chrome-selected → primary-soft, chrome-edge → border-subtle,
text-on-chrome → text-primary, text-on-chrome-muted → text-muted.

## The focus contract

Teal appears in exactly four places: the focused control, the selected list
row, the selected sidebar item, and the primary action. The first three are
drawn the same way: a 3px accent bar on the leading edge plus a soft accent
wash. If teal ever appears on a heading, an icon row or a decorative divider,
the signature is dead. Links inside content use `--ph-primary` because a link
is a target; nothing else qualifies.
