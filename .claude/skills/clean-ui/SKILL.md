---
name: clean-ui
description: OrgChat's clean, neutral UI theme for every kind of user, in light and dark. Use when building, restyling or fixing any screen, modal, form, menu or button in OrgChat, or when the user says "ธีมคลีน", "ธีมนี้", "คลีนๆ", "ทำให้เหมือนหน้า login", "ปรับ UXUI" or /clean-ui.
---

# clean-ui

Calm, familiar screens that anyone in the company can use without learning them. Neutral surfaces, one blue, readable Thai text.

Reference screens: calendar, knowledge base and quotations after login. When unsure, match them. `docs/design/legacy-design.md` still describes the older emerald and slate theme. Where the two disagree, this skill wins.

## Rules

1. **One job per screen.** One filled blue button. Everything else is a plain button or a link.
2. **No decoration on work screens.** The coloured header band is the only colour field. Forms, tables, lists and settings get no illustration, gradient, glow, glass blur, emoji icon, or badge that carries no information. Moments are different, see below.
3. **One box deep.** Never put a card inside a card. Separate list items with a 1px line, not with a box each.
4. **Say it once.** No subtitle that repeats the title, and no second button for the same action.
5. **Label everything.** Inputs have a visible label above them, not only a placeholder. An icon without text needs `aria-label` and `title`, and is only for symbols everyone knows (close, search, show password).
6. **Plain Thai.** Short everyday words, and buttons that name the action ("เข้าสู่ระบบ", "ติดต่อทีมงาน"). Errors say what is wrong and what to do next.
7. **Both themes, always.** A screen is not done until light and dark both work.
8. **Keep what works.** Restyling must not drop a feature, an element `id`, or an `onclick` that JavaScript uses. Search for them before changing markup.

## Colour folders (แฟ้มสี): the frame of every screen

Thai offices sort work in coloured binders, so each menu group has one colour, used in the sidebar, the page header and the selected items of that page. Main buttons keep the accent blue.

| Class on the `<section class="view ui ...">` | Group | Colour |
|---|---|---|
| `g-main` | Main menu, settings | Blue |
| `g-work` | งานและทีม | Green |
| `g-money` | เงินและลูกค้า | Amber |
| `g-know` | ความรู้และ AI | Violet |
| `g-admin` | ผู้ดูแล | Slate |

- The class sets `--band` (pale background), `--ink` (text on it) and `--pic` (drawings). In a page `--active` is the band colour. Text on `--active` uses `--ink`, never `--link`.
- A page is `.ui-wrap` with `<header class="ui-head">` first: title on the left, actions on the right. `.ui-tabs` directly after it become folder tabs joined to the page. Put page filters there.
- Everything else in `.ui-wrap` starts at the same left edge. Never centre a narrow column. Short forms and cards go side by side: `ui-cols`, `ui-cols half` or `ui-stack two`. Short rows of people or articles: `ui-list grid`.
- Add `fit` to `.ui-wrap` when the page should fill the screen without scrolling. A `.ui-list` directly inside a `.ui-card` then scrolls by itself. Screens under 1024 x 600 scroll normally. Check 1366 x 640, 1440 x 800 and 1920 x 950 (`W=` and `H=` for `many.mjs`).
- An empty list that is the only thing on a page gets the chat bubble face automatically from `ui-empty`.
- On phones, cards fill the width and are separated by the page background. The "เพิ่มเติม" menu shows the same groups as coloured tiles.

## Moments: where to add character

The user does not want every screen to be bland (2026-12-04). When nobody has to work on the screen, make it beautiful and fitting: success, welcome, upgrade, empty states, error pages, greeting, weather, lunch picker, voice, emails.

- Give each moment one idea of its own that fits what happened there, and keep the rest quiet.
- Colour fields, large type, drawn SVG art and one short animation are all fine. Respect `prefers-reduced-motion`.
- The text, buttons, contrast, and light and dark rules still apply.
- The chat bubble with a face is the app's character. In templates: `{{ face('ok') }}` from `_parts.html` (`ok`, `lost`, `busy`, `no`). In JavaScript: `$('face-ok').innerHTML` (`ok`, `no`).
- Examples to match: home greeting `.sky`, lunch card, `#voiceOrb`, upgrade steps `.up-steps`.

## Colors

Copy this block to the root element of the screen. Scoping it to an id keeps the variables from leaking into the rest of the app.

```css
#myScreen {
  --page: #f5f6f8;        /* behind the card */
  --card: #ffffff;
  --text: #1b1f27;
  --muted: #586071;       /* secondary text, idle icons */
  --line: #dfe2e8;        /* dividers, card border */
  --field-line: #868f9f;  /* input border */
  --fill: #f2f4f7;        /* hover, quiet button */
  --active: #e8effd;      /* selected item, with --link text */
  --accent: #2563eb;      /* main button, white text */
  --accent-hover: #1d4ed8;
  --link: #1d5ad8;        /* links, focus ring */
  --error-bg: #fdecec;
  --error-text: #a81c1c;
  color-scheme: light;
}
.dark #myScreen {
  --page: #101216;
  --card: #191c22;
  --text: #f1f3f6;
  --muted: #a9b0bd;
  --line: #2e333c;
  --field-line: #6c7585;
  --fill: #242831;
  --active: #22304d;
  --link: #8ab4ff;
  --error-bg: #3d1a1d;
  --error-text: #ffc9c9;
  color-scheme: dark;
}
```

Write component styles with the variables only. A hex value in a component is usually a dark mode bug. Third-party logos may sit on a white tile in both themes.

## Type, size, spacing

- Font: Prompt, weights 400, 500 and 600, served from `static/fonts` through `fonts.css`. Write `font-family: inherit`, because the user can pick another font in settings.
- Prompt has no equal-width digits, so `tabular-nums` does nothing. Numbers in columns, clocks and timers use `font-family: var(--num)`. In tables, put class `n` on the `th` and `td`.
- Size: page title 28px (22px on phones), dialog title 20px, section title 17px, body 15 to 16px, helper text 13 to 14px. Nothing below 13px.
- Line height: 1.5 for UI, 1.75 for paragraphs. Thai vowels and tone marks need the room.
- Radius: 8px for controls, 14px for cards, 16px for dialogs and the main sheet.
- Spacing: 4, 8, 12, 16, 20, 24, 32.
- Touch target: at least 40px. Inputs are 44 to 48px tall, and the main button is 50px.
- Shadow: only on things that float over the page, and small: `0 2px 8px rgba(0, 0, 0, .12)`.

## Parts

| Part | How it looks |
|---|---|
| Card | `--card`, 1px `--line` border, 14px radius, no shadow |
| Input | `--card`, 1px `--field-line` border. Focus: `--link` border plus `box-shadow: 0 0 0 1px var(--link)` |
| Main button | `--accent`, white, weight 600, 8px radius |
| Quiet button | `--fill`, `--text`, no border |
| Link | `--link`, weight 500, underline on hover |
| Side menu item | Icon 18px and text in `--muted`. Selected: `--band` with `--ink` text |
| List or FAQ | Rows at least 52px tall with a `--line` bottom border |
| Dialog | Title and close button on top, body scrolls inside. Closes with Esc, the close button and a click outside. Focus returns to the opener |
| Error | `--error-bg` box with icon and text, next to the field or above the button |
| Light/dark switch | `{{ theme_switch() }}` from `_parts.html`, or `theme_switch('icons')` for a small one. Never write another one |

On work screens, motion only shows what changed, up to 0.2s, with no entrance animations.

On phones, the card loses its border and fills the screen, dialogs go full screen, and side menus become a scrolling row on top.

## Where the app-wide look lives

- `webai/tools/tailwind/tailwind.config.js`: the one palette. `indigo`, `purple`, `sky` and others all point to blue, `teal` to green, `rose` to red, `slate` to neutral. Rebuild with the command in the README beside it.
- `webai/static/css/ui_harmony.css`: shared radius, text sizes, main button, selected item, contrast.
- `webai/static/css/page.css`: the parts for every screen and dialog. Put `ui` on the `<section class="view">` and build with `ui-wrap`, `ui-head`, `ui-card`, `ui-row`, `ui-btn`, `ui-input`, `ui-tabs` and `ui-modal`. The color block above is already in `.ui`. Text size is set with `--fs` in rem, so it follows the size the user picked.
- A dialog is `<div class="ui ui-modal hidden">` with a `data-close` button. `core.js` then closes it with Esc or a click outside. For a read-only dialog, call `openInfoModal(title, html)`. For a form call `openFormModal(title, html, save, { ok, remove })`, for one text box `openNameModal(...)` instead of `prompt()`, and for a menu under a button `openMenu(btn, items)`. `apiSend(url, method, body)` throws when the answer is not ok. They are in `teamwork.js`. Number tables use `ui-scroll` + `ui-table`, and a page with nothing to show uses `ui-notice`.
- Never use the browser's `confirm()`, `alert()` or `prompt()`. Ask before deleting with `if (!await askFirst('ลบงานนี้ใช่ไหม')) return;`, or `showConfirm(title, message, options)` for other questions.
- `webai/static/css/overlays.css`: call windows, map picker, image viewer, tour.
- Pages that open without login (signup, profile photo after signup `/welcome/photo`, password, invite, onboarding, pricing, legal) extend `templates/public_base.html` and use `public.css` and `public.js`: `onSubmit()`, `post()`, `fail(message, fieldId)`. Set `wide = true` for a page instead of one centred card. Shared Jinja parts are in `templates/_parts.html`. Screenshot them with `tools/pub.mjs`.
- A page that only says what happened is `render_template('message.html', title, text, mood, facts, links)`, also used for 404 and 500. Every email goes through `send_email()` in `routes/auth.py` and `templates/email.html`. Never write HTML inside Python.
- `webai/static/css/shell.css`: sidebar, phone menu, toasts. The sidebar markup uses the `nav()` macro in `index.html`.
- Every screen must load its own data in `switchView()` in `chat.js`, or it is empty after a refresh.
- Database times are UTC without a zone. Show them with `serverDate(ts)`, not `new Date(ts)`.

## Traps in this codebase

- Put new styles in `webai/static/css/<screen>.css` and link it in `index.html` after `tailwind.css`. `tailwind.css` is precompiled, so a class not already in it does nothing.
- `style.css` still has old `!important` rules for small screens. Check text size on a phone. Inputs need 16px or iOS zooms in.
- Show people by `display_name`, never the username, and write dates as `14 ธ.ค.`, never `2026-12-14`. In Python use `shared.thai_day()`. Thai holidays live only in `routes/shared.py`, and need new dates every year.
- `style.css` animates `[id$="Overlay"] > div`. Set `animation: none` if the id ends in "Overlay".
- The theme lives in `updateTheme()` and `setTheme()` in `core.js`. The `dark` class on `<html>` is the only signal. Do not read `localStorage` or use `prefers-color-scheme` in component CSS, because the user may have chosen the opposite.
- `style.css` and `mobile.css` still hold old rules tied to ids (`#view-kb ...`). Delete a screen's old rules when you restyle it, or they win on phones. Keep `.view:not(#view-chat)` in `mobile.css`, because it stops the bottom menu covering every screen.
- `chat.js` ends with a long list of `window.x = x`. If you delete `x`, delete that line too, or the rest of the file stops running.
- Templates and scripts use CRLF. `sed -i` in Git Bash strips it.
- After changing CSS or JS, refresh the cache versions from `webai/`: `PYTHONIOENCODING=utf-8 python tools/update_asset_versions.py`.

### Mistakes made before (do not repeat)

- **`done`, `ok`, `bad`, `warn` are global classes.** `.done` strikes text through, and `.ui .bad` / `.ui .warn` recolour text. Putting one on a container restyles everything inside it. A whole kanban column was struck through this way. Prefix state classes on containers (`st-done`), and scope legend text with `.ui` so it beats them.
- **Replacing a CSS block by slicing between two markers can delete newer rules in between.** The kanban card chip styles were lost this way and had to be added back. Grep the block for your own recent selectors before replacing it.
- **`openFormModal(title, html, save, id && {...})` passes `null` for a new item.** Destructuring `null` in the parameter list crashed "เพิ่มงาน" before the dialog opened. `openFormModal` now reads `options || {}`. Keep it that way, and pass `undefined`, not `null`, in new helpers.
- **Rows created by the system have `created_by = 'System'`.** For example, the default kanban columns. A check of "creator or `is_admin()`" locks out org admins, because `is_admin()` is only the site-wide role. Also allow `database.is_org_admin(org_id, user)`.
- **`max-width` on columns leaves an empty strip on wide screens.** At 1920 the kanban board sat on the left with about 400px empty on the right. Always look at 1920 x 950 too, and let columns grow (`flex: 1 1 0` with a larger cap).
- **A 1px `--line` dashed border is almost invisible in dark mode.** Use `color-mix(in srgb, var(--field-line) 55%, transparent)` for dashed drop zones.
- **A card with an empty `.ui-list` inside a `fit` page still keeps `min-height: 60px`.** It showed as a blank band under "ทีมวันนี้". Hide empty lists with `:empty { display: none; }`.
- **Wording that is too short reads as something else.** "เลย 5 ม.ค." was unclear. Keep the full "เลยกำหนด 5 ม.ค.".
- **`.ui label:not(.ui-check, .ui-btn, .ui-icon, .ui-link)` scores (0,2,1).** It beats a plain `.chip > label` rule, including its `:hover` and `:has(:checked)` states. On the reply page the chip text sat at the top, and the selected chip had no background. Start custom label rules with the form or page id.
- **`.fit :is(.kb-cols, .ui-cols) > .ui-card { align-self: start; }` stops cards from stretching.** Two cards meant to fill the height stayed short. Override it with a page-scoped `align-self: stretch`.
- **Old phone rules hide new parts.** `#raEmpty { display: none; }` in the phone block of `page.css` hid the new empty state. Grep `page.css` and `mobile.css` for every id you keep before restyling.
- **Too many logins hit the rate limit for a minute.** That happens with demo restarts plus curl logins plus several `many.mjs` runs. Batch screenshots into one `many.mjs` call with several `ITEMS`.
- **`-webkit-line-clamp: 1` on a padded chip lets the top of line two show in the bottom padding.** Event chips in the home week had a sliver of Thai text under them. For one line, use `white-space: nowrap; text-overflow: ellipsis`.
- **Putting a third item in one hero row squeezed the greeting to three lines at 1366.** Check the narrowest desktop before moving things side by side; on short screens shrink padding instead.
- **The demo login limit is per hour (30), and `RATELIMIT_ENABLED` in the env does not turn it off.** When `many.mjs` says `rate_limit_exceeded` for more than a minute, run `demo.sh stop` then `demo.sh` to reset it.
- **A plain class on a `<p>` inside a `.ui` page loses to the shared paragraph rules.** The "เพื่อนร่วมงาน" label in team chat came out tiny, with no spacing. Start such rules with the container id (`#chatRoomList > .tm-sec`), and check the screenshot.
- **`many.mjs` waits for every promise an item returns.** `askFirst(...)` and other dialogs that wait for an answer hung the whole run for 5 minutes. Wrap them: `setTimeout(() => askFirst(...))`. Close the previous dialog at the start of each item, because all items run on one page.
- **`testapp.sh` only copies code; the running server keeps old Python.** flows6 failed three steps (document access, admin users, LINE groups) until `testapp.sh stop` then `testapp.sh`. Restart before calling a flow failure a bug.
- **flows5.js needs its mocks:** `INIT=.claude/skills/clean-ui/tools/mock5.js`. Without them the drive, reply and meeting steps fail, and the failures look like real bugs.

## Check before finishing

Look at the real page, not only the code. The app runs on `http://localhost:5005` and picks up template changes without a restart.

```bash
node .claude/skills/clean-ui/shot.mjs <output-folder> "openHelp()"
```

For screens after login, use the test app. Never log in to the real one, and never start the server from `webai/`, because `.env` holds live keys.

```bash
bash .claude/skills/clean-ui/testapp.sh        # start, or copy the latest code. "stop" to end
LOGIN='somchai:Passw0rd!123' node .claude/skills/clean-ui/shot.mjs <output-folder> "showView('leave')" http://127.0.0.1:5077/
```

This saves desktop and phone screenshots in both themes and reports sideways overflow. The second argument is optional JavaScript that opens the part to check. Open every image and look for:

- Text that is cut off, too small or hard to read
- Missing icons, and boxes that stayed white in dark mode
- Anything covering the form or its buttons
- More than one blue button competing for attention

To judge a screen with realistic data (a 16-person company after a few weeks of use: chats, feed, calendar, kanban, two weeks of attendance, leave, customers, quotations, documents, receipts, meetings), use the demo app on port 5078. It has its own database, so the flow tests on 5077 are not affected. Data lives in `demo_seed.py`.

```bash
bash .claude/skills/clean-ui/demo.sh          # start: http://127.0.0.1:5078, somchai / Passw0rd!123 (every user has this password)
bash .claude/skills/clean-ui/demo.sh reset    # rebuild the data, for example after editing demo_seed.py
```

`tools/type.js` finds text that is too small, too heavy, cut off, low in contrast or in the wrong font: `AUDIT=.claude/skills/clean-ui/tools/type.js ITEMS="home|leave" node .claude/skills/clean-ui/tools/many.mjs <folder> "" http://127.0.0.1:5077/` (needs `LOGIN`, add `PHONE=1` or `THEME=dark`).

Then try the actions: submit, error, empty, close, keyboard only.
