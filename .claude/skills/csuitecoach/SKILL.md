---
name: csuitecoach
description: Context, workflow and recipes for C-Suite Coach (folder csuitecoach-forms), the user's Anvil app built as native Anvil Forms (Python + HTML templates, a layout, custom components, RepeatingPanels). Executive-education and certification app (C-Suite Coach Institute): programs, briefings, a Casebook, spaced-repetition drills, boardroom challenges, final exams and verifiable certificates. Load this before any feature request, bug fix, restyle, content change or deploy for this app.
---

# C-Suite Coach: working on the app

**Read `APP_MAP.md` first**: it lists this app's pages, components, dialogs, server functions, tables and who
calls what, so changes don't need a re-read of the code. Regenerate it after every change
(`python -I APP_MAKER\standard\app_map.py csuitecoach`) and commit it with the change.

**What it is:** an executive-education and certification app for current and aspiring C-suite leaders. Visitors browse 11 programs (7 role paths + Board Mandates + Hiring Judgment + Finance for Non-Finance Executives + Strategy Execution and Influence; 43 modules, 483 drill items, 54 challenges), module briefings with worked examples and a Casebook of 47 real cases; members drill recall cards and 'advice calls' on Leitner spaced repetition (the CAF Guide method: reveal, rate yourself), write answers to boardroom challenges scored against a rubric, sit final examinations and earn certificates with public verification codes. The 'C-Suite Coach Institute' is the app's own authority, and the app says honestly that its certificates are not accredited.

**Where it lives:**
- Folder `C:\Users\arkvi\Documents\CLAUDE\csuitecoach-forms\` = the git clone of **github.com/arkulinskis/csuitecoach**, branch `master`.
  "git" layout: the folder *is* the Anvil app. Anvil pulls master; pushing is the deploy. Live: **https://csuitecoach.yourupskill.com**.
- Converted to native Anvil Forms on branch `forms` from the JavaScript-template version, merged to master
  2026-11-07. The old folder `csuitecoach` (source layout + tools/deploy.py) is retired: its deploy.py refuses
  to run. Its old guide (`csuitecoach\.claude\skills\csuitecoach\SKILL.md`) still holds product recipes and content notes from the JavaScript
  version: read it for product knowledge only, never for file paths or workflow.
- Patterns from `C:\Users\arkvi\Documents\CLAUDE\APP_MAKER\template-forms` (the sections below are the template's; this app's own
  pages and modules are in APP_MAP.md). Anvil's own agent skills describe the same model: `client-forms`,
  `data-models`, `server-code`, `client-modules`, `anvil-yaml` (APP_MAKER/ANVIL_NOTES.md, "Native Anvil Forms").
- **README.md** lists every feature. Keep it up to date.

**What the user wants:** 'Boardroom Classic': official-looking, navy #14213d/#1b2a4a and gold #b08d57/#c9a66b on ivory #f7f4ec (dark: #0b1220 with gold as the brand colour), Cormorant Garamond headings + Inter, 6px radius, a solid navy header with a gold rule, and **stock photos of people in suits** (Pexels, in assets/ph-*.jpg). Research-based content with real stories, good advice and bad advice to avoid; repetition-based learning like CAF Guide (no multiple choice: reveal and self-rate). Claude assumes details and builds; Claude deploys. Mobile-first: every page must fit 390px.

## Workflow for any change

1. `git pull --ff-only` (Anvil commits "Edited ..." when the user changes something in the IDE; read those commits).
2. Edit: a page's template and Python side by side (`client_code/Pages/X/form_template.html` + `__init__.py`).
3. `python tools/check.py` (no -I) -> **ALL CHECKS PASSED**: Anvil's validator (`anvil validate`, type-checks every
   template and Python file against Anvil's API), JS syntax, asset hashes (`tools/assets.py`), server tests.
   Needs the Anvil CLI once: `npm install -g @anvil-works/anvil-cli`.
4. `python -I tools/ui_test.py` (Docker Desktop running) -> **ALL UI TESTS PASSED**: the folder runs as-is in the
   open-source Anvil App Server (container `csuitecoach-dev`) and headless Chrome walks tools/ui/flow.js, phone.js
   (true 390 px, no sideways scroll), admin.js and a11y.js (axe-core WCAG 2.2 AA on every page, light + dark, plus
   keyboard checks). Client edits show on reload; server edits need `--restart`. `--only a11y.js` runs one script.
   `--shots DIR` = screenshots of every page, desktop + phone, light + dark, guest + member: Read them.
5. Commit only your files as arkulinskis with the Co-Authored-By line; `git push origin master`.
   New tables/columns: tell the user to accept the **Schema Mismatch** alert ("The schema of the source code is correct").

## Architecture

```
anvil.yaml                 startup: module `startup`; db_schema; services; head_html (fonts, Prepsto, theme assets with ?v=)
client_code/
  startup.py               get_me, Privacy & Terms kit, router.start()
  router.py                PAGES (who may open each page), NAV (main menu), _form (page -> Form), go/href/replace
  state.py                 me(), call() (expected {"ok": False} -> toast + None), toast(), store, set_attr, dates
  auth.py                  sign in / up / reset / Continue with Google / sign out
  legal.py                 Privacy & Terms (installed from APP_MAKER/legal-kit; don't edit here)
  Layouts/Shell            header + account menu + footer + phone tab bar; slot "content"; refresh(page)
  Pages/                   Landing, Auth, Home (EXAMPLE), Profile, Admin (overview, feedback, users, demo data)
  Components/              custom components (Initials = the example); wrap any JS engine here
  Items/                   RepeatingPanel item templates: NavLink, ItemCard (EXAMPLE), FeedbackRow, UserRow
  Dialogs/                 dialog Forms for alert(): AddItem (EXAMPLE)
server_code/               common.py (C.*), Accounts, Admin, DemoData, Feedback, ExampleItems (EXAMPLE), SchemaCheck
theme/assets/              app.css (tokens + pages + the role layer), icons.css (generated), app-kit.js, theme.css
                           (loading spinner), icon.svg + PNGs (tools/make_icons.py)
tools/                     check.py, assets.py, build_icons.py, make_icons.py, ui_test.py + ui/, live/drive.mjs, testing/
```

## How things are done here

- **Page** = `client_code/Pages/X/` with `<anvil-form layout="C_Suite_Coach.Layouts.Shell"><anvil-block slot="content">`
  and `class X(XTemplate)` taking `args=()` (the URL parts after `#x/`). Register it in router.py: `PAGES`, `_form`,
  and `NAV` if it belongs in the menu (max 4). Add its address to tools/ui/phone.js and its journey to flow.js.
- **The layout is reused between pages** (open_form keeps the Shell when the layout matches): anything in the Shell
  that depends on the user or the page goes in `Shell.refresh(page)`.
- **Navigation** = plain `<a href="#page">`; in code `router.go("page", arg)`; build links with `router.href`.
- **Static copy** = plain HTML in the template. **Text that changes** = a `Label` (role for the look).
- **Actions** = Anvil `Button` + `@handle("name", "click")`, roles `["btn", "btn-primary", "ic-plus"]`. Button roles
  are aliases of `.ui-btn` in app.css: `btn-primary`, `btn-ghost`, `btn-danger` + `btn-solid`, `btn-sm`, `btn-lg`,
  `btn-icon`, `btn-block`. Icons: role `ic-<name>` on Buttons/Links, `<i class="ic ic-<name>">` in HTML
  (names in app-kit.js `UI.ICONS`; add one there and run tools/build_icons.py).
- **Inputs** = TextBox / TextArea / DropDown / CheckBox (styled by app.css through `.ui input`, `.ui textarea`).
  Read `.text` / `.selected_value` / `.checked`; `pressed_enter` for Enter.
- **Plain HTML that changes** = `anvil:name="x"`, then `self.x.visible`, `self.x.classes["on"] = ...`,
  `self.x.style[...]`; attributes with `state.set_attr(self.x, "href", ...)`. Native clicks:
  `anvil:on-dom:click="self.x_click"` + `def x_click(self, event)`.
- **Lists** = `RepeatingPanel` + an `Items/` Form; never build repeated HTML strings. Bind fields in the item template
  (`bind:text="self.item['title']"`). Grid/flex CSS goes on the panel's items container: `.anvil-role-<role> > div`.
  Item -> page: `self.parent.raise_event("x-something", ...)` + `panel.add_event_handler("x-something", ...)`.
  Role `contents` lets a panel's items join the surrounding grid.
- **Dialogs** = a Form in `Dialogs/`, `alert(Form(...), buttons=[], role="app-dialog")`; it closes itself with
  `self.raise_event("x-close-alert", value=...)`. Yes/no: `confirm(text, title=..., buttons=[("Cancel", False), ("Delete", True)])`.
- **Toasts** = `state.toast(msg, "ok" | "error")` (Anvil Notification with roles).
- **Server calls** = `state.call("fn", ...)` for normal flows (expected `{"ok": False, "error"}` -> toast, returns None);
  a page that shows a friendly state instead (not found, private) calls `anvil.server.call` and checks `ok` itself.
  Server functions: `@anvil.server.callable(require_user=True)`, `C.require_user()` / `C.require_admin()`, ownership
  checks, return plain dicts (`C.ok(...)` / `C.fail("...")`), never other people's emails. Tables are `client: none`.
- **JavaScript** only for engines Python is too slow for (canvas, SVG drawing, WebGL, audio, maps, PDF): put it in
  `theme/assets/<name>.js`, load it in head_html (then `python tools/assets.py`), wrap it in one Python module
  (`from anvil.js import window`) and/or a `Components/` custom component. Little Hero Books is the worked example.

- **Accessibility (WCAG 2.2 AA, the legal bar; 2026-11-04)**: tools/ui/a11y.js runs axe-core on every page (light +
  dark, guest + member) and fails on serious problems; add new pages to its PUBLIC/MEMBER lists. The rules:
  - Text colours reach 4.5:1 on every surface: check new tokens (`--c-faint`, `--c-accent` used as text, status
    colours on their `-soft` fills). Text on good/bad/warn fills is `var(--c-on-status)` (white light, ink dark).
  - Every field has a name: wrap it in `<label class="ui-field"><span>Caption</span>...</label>`, or
    `state.set_control_attr(box, "aria-label", "...")` when the caption isn't a label (set it AFTER `.items` on a
    DropDown: Anvil rebuilds the select). Name/email/phone/password get `autocomplete` (set_control_attr).
  - The page's title Label is a heading: `state.heading(label, 1)` (one per page; Labels render as divs).
  - Toggle buttons say they're on: `.ui-seg` buttons get aria-pressed from the "on" class automatically (app-kit.js);
    elsewhere `state.set_control_attr(btn, "aria-pressed", ...)`. Never `role="tablist"` without real tabs.
  - Messages that appear are read out: roles msg-error/msg-note get role alert/status automatically; other changing
    Labels: `state.live(label)`. Hidden text just for screen readers: Label role `sr`.
  - When a click redraws a RepeatingPanel, keep the keyboard's place: give the item's button a `data-key` and call
    `state.refocus(panel, key)` after the event (PlanPlate's Items/Chip). Buttons have no `.focus()`: `state.focus(btn)`.
  - Images: content images get real alt text (photos: their caption); decorative ones `alt=""`; a Button icon image
    is set to alt="" automatically. Hidden anti-spam fields: `tabindex=-1`, `autocomplete=off`.

- **Design kit (2026-11-05)**: `APP_MAKER/design/README.md` is the bar for every visual change (craft floor, the
  "AI-made" tells, motion rules, worst-case data). app.css carries its CSS between `design-kit:start/end` (easing and
  duration tokens, browser surfaces, text wrapping, press feedback, gentle reduced motion): every transition uses
  `--ease-*` / `--dur-*`, no `ease-in`, no `transition: all`, no eyebrow labels, no gradient text. Checks:
  `python -I APP_MAKER/tools/design_check.py csuitecoach` (source; check.py prints its summary) and tools/ui/design.js
  (rendered, desktop + phone, inside ui_test.py; add new pages to its PUBLIC/MEMBER). Deliberate exceptions:
  `design-ok: <rule>` comment on the line.

## Specialist programs and the team plan (2026-11-18)

- **Content files:** `server_code/content_mandates.py` assembles two programs from separately researched files:
  `content_board_ma.py` (M&A deal + integration, activist investors, their cases, capstone `cap-bmd`),
  `content_board_ai.py` (AI governance: board oversight + practice, cases) and `content_hiring.py` (TRACK `hiring`/HIR,
  5 modules, cases, capstone `cap-hir`). Track `board`/BMD is defined in content_mandates.py. Curriculum.py adds
  `content_mandates.TRACKS`; content_cases.py appends `content_mandates.CASES`. These modules have 8 cards and 4
  advice calls (the older ones 6 and 3). Legal facts move fast: the AI file says "as of November 2026" (EU AI Act
  Digital Omnibus 2026/1744, Colorado SB 26-189): re-check before reusing.
- **Team plan:** `server_code/Teams.py` (tables `teams`, `team_members`; status invited | active | left | removed),
  pages `Pages/Team` (#team, public: visitors get the pitch) and `Pages/Join` (#join/<token>, public), items
  `TeamMemberRow`, `TeamTrack`, `TrackPick`, `JoinTrack`, dialog `PickPrograms`. Privacy line: managers see progress,
  certificates, drills learned, streak, last study day; never answers or exam details (`_member_view`). Invite emails
  go through `anvil.email` (service in anvil.yaml); never put the manager's email in them. Dashboard gets
  `team` from `Teams.team_for_dashboard`. Tests: server tests "team plan" block, tools/ui/team.js (whole journey).

## Course expansion (2026-11-28): two programs, worked examples, more drills

- **New programs:** `server_code/content_finance.py` (TRACK `finance`/FIN, order 10: fin-statements, fin-cash,
  fin-unit, fin-invest; cases wework, carillion, moviepass, quibi; capstone `cap-fin`) and
  `server_code/content_execution.py` (TRACK `execution`/EXE, order 11: exe-okrs, exe-boardpaper, exe-negotiate,
  exe-change, exe-crisiscomms; cases bluebell, united3411, twittermusk; capstone `cap-exe`). Curriculum.py adds them
  with `_add_track`; content_cases.py appends their CASES. 8 cards + 4 advice calls per module, like the specialist ones.
- **Worked examples:** module field `example` = {title, setup, steps[], result}. New modules carry their own; the 34
  older ones get theirs from `content_examples.py` (EXAMPLES by module id), merged in `_add_track`. `module_full`
  returns it and Pages/Module shows a "Worked example" section (`Items/ExampleStep`, CSS `.md-ex*`). Examples use
  fictional companies and round numbers; real facts stay in briefings and cases.
- **Extra drills:** `content_practice.py` (EXTRA by module id) adds 1 card + 1 advice call to each of the 24 older
  modules. They are appended AFTER a module's own items, so item ids (`module:cN`/`:aN`) and members' progress never
  shift: never insert in the middle of a module's cards or advice lists.
- Totals now: 11 programs, 43 modules, 483 drill items (was 327), 54 challenges, 47 cases. Server tests assert them;
  tools/ui/launch.js (in ui_test.py) loads the new programs, modules and cases.
- Sources: each new module and case lists its own; facts checked November 2026.

## Boardroom Call, second opinions, First 90 days (2026-11-20)

- **No model answers before the answer (integrity rule):** `Curriculum.challenge_public` never has `model`/`rubric`
  (only `rubric_count`). Module challenges: the page calls `reveal_challenge` after the answer is written. Exams:
  `Exams.lock_exam_answer` saves the capstone answer in `exams.detail["answer"]` and only then returns model + rubric;
  `submit_exam` scores the saved answer (its `answer` argument is ignored). Server tests check get_exam has no model.
- **Boardroom Call:** `Curriculum.CALL_ROTATION` (every module challenge id in program order, 43 since 2026-11-28), `call_for(day)` = by
  Monday's ordinal // 7, so the same all week and the next one each Monday. `#call` is resolved in `router.show()`
  (get_boardroom_call, then replaceState to `#challenge/<id>`; there is no Call page). Visitors: `get_challenge_preview`
  (module 1 of any program, or this week's call; else allowed=False -> enrol card) and `reveal_challenge`; the score is
  computed in the page and the attempt waits in localStorage `pending_call` (JSON, 24 h) until sign-up, when
  Pages/Challenge submits it. No visitor data reaches the server. Card: `Components/CallCard` (landing + Home).
- **Second opinions:** `server_code/Reviews.py`, table `reviews`, pages `Pages/Review` (#review/<token>), items
  `ReviewRow` (on Pages/Challenge), the button in `Items/AttemptRow` (event x-ask). Public `get_review` gives the
  owner's first name only; `submit_review` once per link (transaction), name <= 60, comment <= 1000, points clamped by
  `Learning.score_points`. Calibration (`Reviews.calibration`) on Home via `get_dashboard`.
- **First 90 days:** `content_transition.py` (sourced steps: BASE + ROLE_STEPS + SITUATION_STEPS + ORIGIN_STEPS; step
  ids are stored in members' ticks, never rename), `server_code/Transition.py` (table `transitions`, one per member),
  `Pages/Ninety` with `Items/PlanWeek` + `Items/PlanStep` (tick -> `page.tick()`), print CSS. The address keeps the
  choices (`#ninety/cfo/turnaround/external`).
- `get_dashboard` reads `reviews`/`transitions` through `Learning._safe`, and DemoData skips them, so the app works
  before the Schema Mismatch is accepted.

## Recipes

- **New table or column:** `db_schema` in anvil.yaml (same shape as the existing tables, `client: none`), then add it
  to server tests. Deploy, then the Schema Mismatch step. Personal data -> the legal kit (below).
- **New server function:** in a server module + tests in tools/testing/test_server.py (happy path, bad input,
  someone not allowed; public ones in `PUBLIC`).
- **Demo content:** DemoData.py (`is_demo=True`, `DEMO_TABLES`, children first).
- **Restyle:** tokens at the top of app.css (light and dark blocks), fonts in head_html, the spinner in theme.css
  (`python -I APP_MAKER/tools/loaders.py apply csuitecoach <preset>`), `LEGAL_THEME` in startup.py.
- **Icon:** edit theme/assets/icon.svg, `python -I tools/make_icons.py`, then `python tools/assets.py`.

## Gotchas

- The local App Server (1.18) lags hosted Anvil: no `HtmlComponent.attrs` (use state.set_attr), `Notification(role=)`
  raises (state.toast falls back), notifications are `.anvil-alert[data-notify]`, components are wrapped in
  `<anvil-dropzone>` (app.css: `display: contents`). app.css styles both. Test on hosted Anvil too for big changes.
- Anvil's alert() without `large=True` is a 300 px modal: our role `app-dialog` widens it.
- Headless Chrome: Anvil's service worker breaks reused profiles (drive.mjs bypasses it); phone width needs device
  emulation (`MOBILE=390,844`), windows can't go below ~500 px.
- `require_secure_passwords` rejects leaked passwords: tests use random ones.
- Heredocs in the Bash tool mangle quotes: write files with the Write tool.
- A script's `el.focus()` doesn't always match `:focus-visible`, so tests check focus rings through the CSS rules,
  not computed styles. Never put `outline: none` on `input:focus` without `:not([type=checkbox]):not([type=radio])`.
- Never write Anvil's theme-colour token pattern (percent, `color:`, name, percent) in theme.css.

## Privacy & Terms (legal kit)

From `C:/Users/arkvi/Documents/CLAUDE/APP_MAKER/legal-kit`: change `apps/csuitecoach.json`, then there
`python -I build.py csuitecoach && python -I install.py csuitecoach` (writes theme/assets/legal-kit.js,
client_code/legal.py, server_code/legal_server.py and the head_html tag), then `python tools/assets.py` and deploy.
Sign-up keeps the tick box (`legal.consent_field()` in Pages/Auth). Feedback = Prepsto only ("Submit feedback").
- Client and server modules share ONE Python package: a server module can't have the same name as a client
  package or module (server `Items.py` + client `Items/` = "Cannot resolve imported module"). The template's example
  server module is `ExampleItems.py` for that reason.

## The Boardroom, Monday moves, readiness, lifetime (2026-12-26)
- **New Dawn (2026-12-26)**: Boardroom.py (rules, replayed from the saved rounds on every call) + content_boardroom.py (scenarios;
  every company invented, every fact sourced), Pages/Boardroom, Items/Board*/SeatButton/ScenarioRow/MissedMove, Components/BoardTable
  over theme/assets/cs-nd.js (ND.stage). Moves.py (Monday moves), Readiness.py (AREAS: every module in exactly one), CasePages.py
  (/casebook, /case/<id>), Components/Listen over cs-listen.js, styles in cs-nd.css. Tables boardroom_runs, monday_moves.
  Lifetime gate: Curriculum.full_access/module_open/challenge_open/locked. C.name_of never builds a name from an email.
- A new Boardroom scenario: copy the shape in content_boardroom.py (six seats, five rounds, six moves each: four sound, two traps;
  `back` entries name a move from an earlier round), give each person a look in LOOKS (cs-nd.js), run tools/testing/test_server.py.

## Hostile directors, statements, the working pages (New Dawn round 2, 2026-12-27)
- **Hostile.py + content_hostile.py:** everything is replayed from the saved texts (`play`), the browser never sends a verdict. A rule = what it looks for, how it
  asks (quoting the member's words), how a reply answers it. New decision or rule: each ready reply must pass its own rule (tools/testing/test_server.py).
- **Numbers.py + content_numbers.py:** the rows are worked out from few inputs, and a test proves that the sums add up and that the worry follows from the figures.
- **OwnCases.py + client masking.py:** the text with real names never leaves the page. The server refuses mail addresses and phone numbers. `Hostile` runs on an own
  case are deleted with it.
- **Coach.py:** a client is a link row (coach, client, status). Every read goes through the link and checks who asks; the coach reads `released` only. Leaving clears
  what the coach could see. FREE_CLIENTS 1, MAX_CLIENTS 40. Invoices count in cents, numbers are never reused, a wrong one is void.
- **Circles.py:** peer groups: one industry once, five seats, others' takes only after your own. Matching only among members who asked.
- **Monday.py:** MINIMUM = 10 people before a split is shown. Nothing sends mail; `users.monday_optin` only counts wishes.
- **Experts.py:** a named reviewer: hidden until `agreed` and `live`. Never enter an invented person.
- **Memos.py** (rules, .docx and .txt through Files.py), **Record.py** (public by token, closed by default), **content_ninety.py** (lists per role).
- Client: `Items/Line` = a row with title, sub, state and up to three buttons (tells the page `x-act`). Styles in `cs-work.css`. `cs.paper` (called by router.show,
  list UPRIGHT) turns the printed page upright; the certificate prints on its side. Print always uses the light colours.
- Two people at once: every saving function is `@tables.in_transaction`; memos and notes also carry a `rev`, and an older one is kept as a copy or refused.

## Recorded lessons
`#audio` (Pages/Audio) and the bar on lesson pages (Components/RecordingBar) play the course read aloud, from the private Cloudflare bucket `yourupskill-voice`.
The paywall (server_code/Recordings.py) is ALWAYS up, also before a Stripe key exists: only the free sample plays without a purchase. App Secret `voice_key`.
Shared files: edit them in APP_MAKER/new-dawn/kit/voice and run `voice_rollout.py apply`, not here. `recordings_data.py` is generated. After changing course text: course-voice/run.py, media/voice/voice_r2.py upload, `voice_rollout.py data`.
Test: `python tools/testing/test_recordings.py`.

## First principles
`#principles` (Pages/Principles) and the strip on lesson pages (Components/PrincipleStrip): the few principles of this field, the rule sold in place of each, a sorting drill, and which principle every lesson trains.
Texts: APP_MAKER/principles/content/csuitecoach.json, never `content_principles.py` (generated). Shared files: APP_MAKER/principles/kit. Every text there is also recorded, so after a change follow the steps at the top of APP_MAKER/principles/rollout.py.
A new lesson needs a line under `pages`. Test: `python tools/testing/test_principles.py`.
