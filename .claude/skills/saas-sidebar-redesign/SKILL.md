---
name: saas-sidebar-redesign
description: Redesign a Vue 3 application's UI into a modern SaaS-style layout - left vertical navigation sidebar (collapsible on desktop, drawer on mobile) replacing a top nav bar, a design-token spacing scale, and consistent polished components. Use when asked to modernize a Vue 3 app's layout, move navigation into a sidebar, or make the UI look like a professional SaaS product.
---

# SaaS Sidebar Redesign (Vue 3)

This skill converts a Vue 3 app with a top navigation bar into a SaaS-style shell:

```
+-----------+--------------------------------------+
|  Logo     |  Topbar (page title / utilities)     |
|           +--------------------------------------+
|  Nav      |  Optional sub-bar (filters, tabs)    |
|  items    +--------------------------------------+
|           |                                      |
|           |  Content (max-width, token spacing)  |
|  ------   |                                      |
|  Footer   |                                      |
+-----------+--------------------------------------+
```

The files in `references/` are **starting points to adapt**, not code to paste. Every app has different
routes, labels, i18n, palettes and widgets. Read the app first, then fit the templates to it.

## Guardrails

- **Presentation only.** Do not change business logic, data fetching, API calls, store logic, or route paths.
- **No new dependencies.** Icons are inline SVG. No UI framework, no icon package, no Tailwind unless the app already uses it.
- **Respect project rules.** Read `CLAUDE.md` (root and `client/`) and any design-system notes first. Keep the
  existing brand palette, the language rules (for example "no emojis in UI"), and delegation rules. If the project
  says `.vue` edits go to a particular agent, give that agent this file as its brief.
- **Work on a branch** and keep the change reviewable: shell first, then dependents, then component normalization.
- **Keep i18n intact.** Nav labels that go through `t()` stay translated. Add missing keys to every locale file
  rather than hardcoding text.

## Step 0: Discover (read-only)

Answer these before editing anything. Write the answers down; they drive every later step.

| Question | Where to look |
|---|---|
| Where is the router and what are the routes? | `src/main.js`, `src/router/index.js` |
| What does the current nav look like? Which links, labels, active-state logic? | `src/App.vue` or a `TopNav`/`Header` component |
| Where do global styles live? Scoped or global? | `<style>` without `scoped` in `App.vue`, `src/style.css`, `src/assets/*.css`, imports in `main.js` |
| Are there CSS variables or breakpoints already? | grep `--`, `@media` |
| Which shared classes exist (card, page-header, stat-card, badge, table)? | the global stylesheet |
| Which views **re-declare** those shared classes in scoped CSS with different values? | grep each shared class name across `src/views` and `src/components` |
| What is sticky or fixed and depends on the header height? | grep `sticky`, `fixed`, `top:` with a px value equal to the header height |
| Which dropdowns or popovers are anchored to the header? | `position: absolute` with `top: calc(100% ...)` in header widgets |
| What z-index layers exist (header, dropdowns, modals)? | grep `z-index` |
| Is there i18n? Which nav labels are hardcoded? | `useI18n`, `vue-i18n`, `$t(`, locale files |
| What is the palette and font? | the `body` rules and repeated hex values |
| Does the app support dark mode? | `prefers-color-scheme`, a theme toggle |

## Step 1: Design tokens

1. Create `src/styles/tokens.css` from `references/tokens.css`.
2. **Map the app's existing colors onto the tokens.** Replace the template values with the app's real neutrals,
   accent and status colors, so the brand stays the same and only gets more consistent.
3. Import it once, first, in `main.js`: `import './styles/tokens.css'`.
4. Add dark-mode overrides **only** if the app already supports dark mode.

Scales to use everywhere afterwards:
- **Spacing:** 4px base, `--space-1` (4px) to `--space-12` (48px). Page padding `--space-8`; card padding `--space-6`; gaps between cards `--space-6`; gaps inside a component `--space-2`/`--space-3`.
- **Radius:** `--radius-sm` 6px (inputs, badges), `--radius-md` 8px (buttons, nav items), `--radius-lg` 12px (cards, modals).
- **Type:** `--text-xs` to `--text-3xl`. Page title `--text-2xl`/700, card title `--text-base`/600, body `--text-sm`.
- **Elevation:** cards are a 1px border plus `--shadow-sm`. Use stronger shadows only for dropdowns and modals.

## Step 2: App shell and sidebar

1. Create `src/styles/layout.css` from `references/layout.css` (import it after tokens) **or** put the shell rules
   in the root component's global style block, whichever matches where the app keeps global CSS.
2. Create `src/components/AppSidebar.vue` from `references/AppSidebar.vue`. Adapt:
   - the `navItems` array: one entry per existing nav link, keeping the **same route paths** and **same label source** (`t('nav.x')` or the literal text)
   - one inline SVG icon per item: 20x20, `stroke="currentColor"`, `stroke-width="1.75"`, `fill="none"`, with simple
     outline shapes that fit the item's meaning (grid for overview, box for inventory, receipt for orders, wallet for finance, line chart for forecasts and reports)
   - the brand block: reuse the existing logo or app name and subtitle
3. Replace the top header in the root component with:

```vue
<div class="app-shell" :class="{ 'is-collapsed': collapsed }">
  <AppSidebar v-model:collapsed="collapsed" v-model:mobile-open="mobileOpen" />
  <div class="app-main">
    <header class="app-topbar">
      <button class="icon-btn sidebar-toggle-mobile" @click="mobileOpen = true" aria-label="Open navigation">...</button>
      <!-- page title (from route meta or the nav item) and utility widgets -->
    </header>
    <!-- existing sub-bars such as filters go here, unchanged except for their sticky offset -->
    <main class="app-content"><router-view /></main>
  </div>
  <!-- existing modals stay at the root -->
</div>
```

4. Active state: use `router-link`'s `active-class` / `exact-active-class` (exact for `/`) instead of hand-written
   `$route.path === ...` checks.
5. Collapse state: keep it in the root component and save it to `localStorage` inside `try/catch`, so it still
   renders when storage is blocked.
6. Mobile (below 1024px): the sidebar becomes an off-canvas drawer with a backdrop. Close it on backdrop click,
   on Esc, and on route change. The collapse button is hidden on mobile.
7. Where utility widgets (language switcher, profile menu, notifications) go: put them in the **topbar right** by
   default, which needs the fewest dropdown changes. Move them into the sidebar footer only when the topbar
   would otherwise be empty, and then flip their dropdowns (Step 3).

## Step 3: Fix dependents

- **Sticky offsets:** anything that used `top: <old header height>` becomes `top: var(--topbar-h)` (or `0` if it
  is now the first sticky element in `.app-main`). Full-width bars lose their own `max-width` container and inherit
  the content column's padding.
- **Dropdown direction:** popovers that moved into the sidebar footer must open upward
  (`bottom: calc(100% + var(--space-2))`) or to the right. Popovers in the topbar can stay as they are, but check
  they don't overflow the viewport at 375px.
- **z-index ladder** (define it in tokens and use it everywhere): content 1, sticky bars 20, topbar 30,
  sidebar 40, drawer backdrop 45, drawer 50, dropdowns 60, modals 100 or higher (keep the existing modal value if it is already higher).

## Step 4: Normalize components

1. Rewrite the shared global classes (`.page-header`, `.card`, `.card-header`, `.card-title`, `.stats-grid`,
   `.stat-card`, tables, `.badge`, `.loading`, `.error`) to use tokens. Keep the class names so templates don't change.
2. For every scoped redefinition found in Step 0:
   - if it only **re-declares** the shared class with slightly different spacing, size, radius or shadow, **delete it**
   - if it adds **real behavior** (a different layout such as flex with a meta slot, a variant like a colored left border), keep it, but switch its values to tokens
   - if a view invented a parallel class for the same idea (`.kpi-grid` and `.stats-grid-finance` next to `.stats-grid`), use the shared class where the visuals are the same, and otherwise convert its values to tokens
3. Page header pattern: title (`--text-2xl`, 700, tight letter-spacing), a muted description underneath, and optional actions on the right.
4. Tables: sticky header row inside its card, `--text-xs` uppercase muted headers, row hover tint, numeric columns right-aligned when easy to do.
5. Remove hardcoded hex colors from styles you touch; use the tokens.
6. **View-level responsiveness.** A responsive shell is not enough: grep every view for fixed multi-column grids
   (`repeat(2, 1fr)`, `1fr 1fr`) and fixed pixel widths (`width: 200px` on charts or SVGs) with no `@media` rule.
   Collapse them to one column below the drawer breakpoint, give grid children `min-width: 0`, and make charts either
   scale (SVG `width: 100%` plus `viewBox`) or scroll inside their card (`overflow-x: auto`).

## Step 5: Polish checklist

- [ ] One spacing rhythm: page padding, card padding and grid gaps all come from the scale
- [ ] One card style, one radius per element type
- [ ] `:focus-visible` ring (`--focus-ring`) on links, buttons, selects and nav items
- [ ] Hover and active states on nav items, buttons and table rows
- [ ] Nav items and icon buttons are at least 40px tall; touch targets on mobile are 44px
- [ ] Transitions of 150-200ms on width, transform and color, disabled under `prefers-reduced-motion: reduce`
- [ ] Collapsed sidebar: icons centered, labels hidden visually but kept for screen readers (`title` or `aria-label` on the link)
- [ ] No horizontal page scroll at 375px; wide tables scroll inside their card (`overflow-x: auto`)
- [ ] Font: if the stack names a webfont that is never loaded, either load it or put the system stack first, then tell the user which you did
- [ ] Project language and content rules are still followed (for example no emojis)
- [ ] Closed mobile drawer is out of the tab order: `visibility: hidden` when closed (with a delayed visibility
      transition so the slide-out still animates), not just `translateX(-100%)`
- [ ] Drawer focus: opening moves focus into the drawer and closing returns it to the hamburger. The hamburger has
      `aria-expanded` and `aria-controls`; the open drawer has `role="dialog"` and `aria-modal="true"`
- [ ] Focus rings survive forced-colors mode: use `outline: 2px solid transparent` together with the box-shadow ring, never `outline: none` on its own
- [ ] `mobileOpen` resets to false when the viewport crosses into desktop width (a `matchMedia` listener cleaned up on unmount)
- [ ] Esc closes the drawer only when it is open and no modal is on top
- [ ] Topbar dropdowns work with the keyboard (Enter and Space activate items, and the menu doesn't close on blur before Tab reaches them).
      If they don't, flag it: after the redesign these widgets are often the only path to their actions

## Step 6: Verify

1. `npm run build` passes.
2. With the dev server running, open the app in a browser (Playwright MCP if available) and check:
   - every route renders and the correct sidebar item is active
   - collapse and expand work, and the state is still there after a reload
   - at 1024px and 375px: the drawer opens from the topbar button and closes on backdrop click, on Esc and on navigation; the page doesn't scroll horizontally
   - existing features still work: filters change data, dropdowns open fully on screen, modals sit above the sidebar
   - every locale shows translated nav labels
3. Take screenshots at 1440px and 375px for the summary.
   - **Headless Chromium and Edge do not honor `--window-size` below about 500px.** The layout is rendered at about 500px and
     the screenshot is cropped to 375, which shows content cut off at the right edge even when the layout is correct.
     For a real 375px viewport, use Playwright or device emulation, or load the app in an `<iframe style="width:375px">`
     inside a wider window. Serve that wrapper page over `http://localhost`, not `file://`, or the app's API calls
     may never resolve.
   - Let data load before you capture: a "Loading..." screenshot proves nothing about the content layout.
4. Report to the user: files changed, overrides removed, anything left that is inconsistent or out of scope.
