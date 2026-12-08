<!--
  AppSidebar - TEMPLATE. Adapt navItems (paths, labels, icons) and the brand block to the target app.
  Props use v-model so the parent owns state:
    v-model:collapsed    desktop icon-only mode
    v-model:mobile-open  drawer open below 1024px

  ADAPT - the PARENT (root component) must also do the following; this file cannot:
    1. Hamburger button: aria-controls="app-sidebar", :aria-expanded="mobileOpen", and a template ref.
    2. Focus management: when mobileOpen becomes true, await nextTick() then focus the first
       link inside #app-sidebar; when it becomes false, await nextTick() then focus the hamburger ref.
    3. Breakpoint reset: const mq = window.matchMedia('(min-width: 1024px)'); on its 'change'
       event, if mq.matches set mobileOpen = false (remove the listener on unmount).
       The drawer role/aria-modal below assume mobileOpen is only ever true below 1024px.
-->
<template>
  <div
    v-if="mobileOpen"
    class="sidebar-backdrop"
    aria-hidden="true"
    @click="$emit('update:mobileOpen', false)"
  ></div>

  <!-- id is the target of the hamburger's aria-controls. role/aria-modal/aria-label apply only
       while the drawer is open; on desktop the aside is a plain landmark, not a dialog. -->
  <aside
    id="app-sidebar"
    class="sidebar"
    :class="{ 'is-collapsed': collapsed, 'is-open': mobileOpen }"
    :role="mobileOpen ? 'dialog' : null"
    :aria-modal="mobileOpen ? 'true' : null"
    :aria-label="mobileOpen ? 'Main navigation' : null"
  >
    <div class="sidebar-brand">
      <div class="brand-mark" aria-hidden="true">{{ brandInitial }}</div>
      <div v-show="!collapsed" class="brand-text">
        <span class="brand-name">{{ brandName }}</span>
        <span v-if="brandSubtitle" class="brand-subtitle">{{ brandSubtitle }}</span>
      </div>
    </div>

    <nav class="sidebar-nav" aria-label="Main navigation">
      <router-link
        v-for="item in navItems"
        :key="item.to"
        :to="item.to"
        class="nav-item"
        :exact-active-class="item.exact ? 'is-active' : ''"
        :active-class="item.exact ? '' : 'is-active'"
        :title="collapsed ? item.label : undefined"
        :aria-label="collapsed ? item.label : undefined"
      >
        <svg class="nav-icon" viewBox="0 0 24 24" width="20" height="20" fill="none"
             stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"
             aria-hidden="true" v-html="item.icon"></svg>
        <span v-show="!collapsed" class="nav-label">{{ item.label }}</span>
      </router-link>
    </nav>

    <div class="sidebar-footer">
      <slot name="footer" :collapsed="collapsed" />
      <button
        class="collapse-btn"
        type="button"
        :aria-expanded="!collapsed"
        :aria-label="collapsed ? 'Expand sidebar' : 'Collapse sidebar'"
        @click="$emit('update:collapsed', !collapsed)"
      >
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor"
             stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"
             :style="{ transform: collapsed ? 'rotate(180deg)' : 'none' }">
          <path d="M15 18l-6-6 6-6" />
        </svg>
        <span v-show="!collapsed">Collapse</span>
      </button>
    </div>
  </aside>
</template>

<script>
import { computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'

// Icon paths are plain SVG children (static, authored here - never user input).
const ICONS = {
  grid: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
  box: '<path d="M21 8l-9-5-9 5v8l9 5 9-5z"/><path d="M3 8l9 5 9-5"/><path d="M12 13v8"/>',
  receipt: '<path d="M6 2h12v20l-3-2-3 2-3-2-3 2z"/><path d="M9 7h6M9 11h6M9 15h4"/>',
  wallet: '<rect x="2" y="6" width="20" height="14" rx="2"/><path d="M2 10h20"/><path d="M16 15h2"/>',
  trend: '<path d="M3 17l6-6 4 4 8-8"/><path d="M15 7h6v6"/>',
  chart: '<path d="M3 3v18h18"/><rect x="7" y="12" width="3" height="5"/><rect x="12" y="8" width="3" height="9"/><rect x="17" y="5" width="3" height="12"/>'
}

export default {
  name: 'AppSidebar',
  props: {
    collapsed: { type: Boolean, default: false },
    mobileOpen: { type: Boolean, default: false },
    brandName: { type: String, default: 'App' },
    brandSubtitle: { type: String, default: '' }
  },
  emits: ['update:collapsed', 'update:mobileOpen'],
  setup(props, { emit }) {
    const route = useRoute()

    // ADAPT: one entry per existing nav link. Keep the app's route paths and label source (e.g. t('nav.x')).
    const navItems = computed(() => [
      { to: '/', label: 'Overview', icon: ICONS.grid, exact: true },
      { to: '/inventory', label: 'Inventory', icon: ICONS.box },
      { to: '/orders', label: 'Orders', icon: ICONS.receipt }
    ])

    const brandInitial = computed(() => (props.brandName || 'A').charAt(0).toUpperCase())

    // Close the mobile drawer whenever navigation happens.
    watch(() => route.fullPath, () => emit('update:mobileOpen', false))

    // ADAPT: CSS selector matching this app's open modal/dialog overlays. While one is in the DOM,
    // Esc belongs to it, so the drawer must not also close. Other apps use different classes
    // (e.g. '[role="dialog"]:not(#app-sidebar)', '.modal', '.v-overlay--active').
    const MODAL_OPEN_SELECTOR = '.modal-overlay'

    const onKeydown = (e) => {
      if (e.key !== 'Escape' || !props.mobileOpen) return
      if (document.querySelector(MODAL_OPEN_SELECTOR)) return
      emit('update:mobileOpen', false)
    }
    onMounted(() => window.addEventListener('keydown', onKeydown))
    onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))

    return { navItems, brandInitial }
  }
}
</script>

<style scoped>
.sidebar {
  position: fixed;
  inset: 0 auto 0 0;
  z-index: var(--z-sidebar);
  width: var(--sidebar-w);
  display: flex;
  flex-direction: column;
  background: var(--sidebar-bg);
  border-right: 1px solid var(--color-border);
  transition: width var(--duration) var(--ease), transform var(--duration) var(--ease);
}
.sidebar.is-collapsed { width: var(--sidebar-w-collapsed); }

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-h);
  padding: 0 var(--space-4);
  border-bottom: 1px solid var(--color-border);
  flex-shrink: 0;
}
.brand-mark {
  width: 32px; height: 32px; flex-shrink: 0;
  display: grid; place-items: center;
  border-radius: var(--radius-md);
  background: var(--color-text);
  color: var(--color-surface);
  font-weight: 700;
}
.brand-text { display: flex; flex-direction: column; min-width: 0; }
.brand-name { font-weight: 700; color: var(--color-text); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.brand-subtitle { font-size: var(--text-xs); color: var(--color-text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-4) var(--space-3);
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}
.nav-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-height: 40px;
  padding: 0 var(--space-3);
  border-radius: var(--radius-md);
  color: var(--sidebar-text);
  font-weight: 500;
  text-decoration: none;
  transition: background var(--duration) var(--ease), color var(--duration) var(--ease);
}
.nav-item:hover { background: var(--sidebar-item-hover); color: var(--sidebar-text-active); }
/* Transparent outline (not "none") so forced-colors / Windows High Contrast still draws a ring */
.nav-item:focus-visible { outline: 2px solid transparent; outline-offset: 2px; box-shadow: var(--focus-ring); }
.nav-item.is-active { background: var(--sidebar-item-active); color: var(--sidebar-item-active-text); font-weight: 600; }
.nav-icon { flex-shrink: 0; }
.sidebar.is-collapsed .nav-item { justify-content: center; padding: 0; }

.sidebar-footer {
  padding: var(--space-3);
  border-top: 1px solid var(--color-border);
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}
.collapse-btn {
  display: flex; align-items: center; gap: var(--space-3);
  min-height: 40px; padding: 0 var(--space-3);
  border: 0; border-radius: var(--radius-md);
  background: transparent; color: var(--color-text-muted);
  font: inherit; cursor: pointer;
}
.collapse-btn:hover { background: var(--sidebar-item-hover); color: var(--color-text); }
.collapse-btn:focus-visible { outline: 2px solid transparent; outline-offset: 2px; box-shadow: var(--focus-ring); }
.sidebar.is-collapsed .collapse-btn { justify-content: center; padding: 0; }

.sidebar-backdrop { display: none; }

@media (max-width: 1023px) {
  .sidebar,
  .sidebar.is-collapsed {
    width: var(--sidebar-w);
    z-index: var(--z-drawer);
    transform: translateX(-100%);
    /* Closed drawer is off-screen but would still be tabbable; hide it from focus and AT.
       Visibility flips only after the slide-out finishes (delay = --duration) so it still animates. */
    visibility: hidden;
    transition: transform var(--duration) var(--ease), visibility 0s linear var(--duration);
  }
  .sidebar.is-open {
    transform: translateX(0);
    visibility: visible;
    box-shadow: var(--shadow-lg);
    /* Become visible immediately on open so the slide-in is seen and focus can move in */
    transition: transform var(--duration) var(--ease), visibility 0s;
  }
  /* Drawer always shows labels; collapsing only applies on desktop */
  .sidebar.is-collapsed .nav-item { justify-content: flex-start; padding: 0 var(--space-3); }
  .collapse-btn { display: none; }
  .sidebar-backdrop {
    display: block;
    position: fixed; inset: 0;
    z-index: var(--z-backdrop);
    background: rgba(15, 23, 42, 0.4);
  }
}
</style>
