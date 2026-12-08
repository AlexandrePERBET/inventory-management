<template>
  <div
    v-if="mobileOpen"
    class="sidebar-backdrop"
    aria-hidden="true"
    @click="$emit('update:mobileOpen', false)"
  ></div>

  <aside
    id="app-sidebar"
    class="sidebar"
    :class="{ 'is-collapsed': collapsed, 'is-open': mobileOpen }"
    :role="mobileOpen ? 'dialog' : null"
    :aria-modal="mobileOpen ? 'true' : null"
    :aria-label="mobileOpen ? t('nav.mainNavigation') : null"
  >
    <div class="sidebar-brand">
      <div class="brand-mark" aria-hidden="true">{{ brandInitial }}</div>
      <div class="brand-text">
        <span class="brand-name">{{ t('nav.companyName') }}</span>
        <span class="brand-subtitle">{{ t('nav.subtitle') }}</span>
      </div>
    </div>

    <nav class="sidebar-nav" :aria-label="t('nav.mainNavigation')">
      <router-link
        v-for="item in navItems"
        :key="item.to"
        :to="item.to"
        class="nav-item"
        :exact-active-class="item.exact ? 'is-active' : ''"
        :active-class="item.exact ? '' : 'is-active'"
        :title="item.label"
        :aria-label="item.label"
      >
        <svg class="nav-icon" viewBox="0 0 24 24" width="20" height="20" fill="none"
             stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"
             aria-hidden="true" v-html="item.icon"></svg>
        <span class="nav-label">{{ item.label }}</span>
      </router-link>
    </nav>

    <div class="sidebar-footer">
      <button
        class="collapse-btn"
        type="button"
        :aria-expanded="!collapsed"
        :aria-label="collapsed ? t('nav.expand') : t('nav.collapse')"
        :title="collapsed ? t('nav.expand') : t('nav.collapse')"
        @click="$emit('update:collapsed', !collapsed)"
      >
        <svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor"
             stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"
             :style="{ transform: collapsed ? 'rotate(180deg)' : 'none' }">
          <path d="M15 18l-6-6 6-6" />
        </svg>
        <span class="collapse-label">{{ t('nav.collapse') }}</span>
      </button>
    </div>
  </aside>
</template>

<script>
import { computed, watch, onMounted, onBeforeUnmount } from 'vue'
import { useRoute } from 'vue-router'
import { useI18n } from '../composables/useI18n'

// Static, authored SVG children (never user input).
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
    mobileOpen: { type: Boolean, default: false }
  },
  emits: ['update:collapsed', 'update:mobileOpen'],
  setup(props, { emit }) {
    const route = useRoute()
    const { t } = useI18n()

    // t() is read inside the computed so labels update when the locale changes.
    const navItems = computed(() => [
      { to: '/', label: t('nav.overview'), icon: ICONS.grid, exact: true },
      { to: '/inventory', label: t('nav.inventory'), icon: ICONS.box },
      { to: '/orders', label: t('nav.orders'), icon: ICONS.receipt },
      { to: '/spending', label: t('nav.finance'), icon: ICONS.wallet },
      { to: '/demand', label: t('nav.demandForecast'), icon: ICONS.trend },
      { to: '/reports', label: t('nav.reports'), icon: ICONS.chart }
    ])

    const brandInitial = computed(() => (t('nav.companyName') || 'A').charAt(0).toUpperCase())

    // Close the mobile drawer whenever navigation happens.
    watch(() => route.fullPath, () => emit('update:mobileOpen', false))

    const onKeydown = (e) => {
      if (e.key !== 'Escape' || !props.mobileOpen) return
      // mobileOpen is only ever true below 1024px (App resets it on breakpoint change).
      // Modals are teleported to body and only exist in the DOM while open; let Esc act on them instead.
      if (document.querySelector('.modal-overlay')) return
      emit('update:mobileOpen', false)
    }
    onMounted(() => window.addEventListener('keydown', onKeydown))
    onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown))

    return { t, navItems, brandInitial }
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
  border-right: 1px solid var(--sidebar-border);
  transition: width var(--duration) var(--ease), transform var(--duration) var(--ease);
}
.sidebar.is-collapsed { width: var(--sidebar-w-collapsed); }

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  height: var(--topbar-h);
  padding: 0 var(--space-4);
  border-bottom: 1px solid var(--sidebar-border);
  flex-shrink: 0;
}
.brand-mark {
  width: 32px;
  height: 32px;
  flex-shrink: 0;
  display: grid;
  place-items: center;
  border-radius: var(--radius-md);
  /* Navy would vanish on the navy sidebar, so the mark is a white tile with a navy glyph */
  background: var(--sidebar-text-active);
  color: var(--sidebar-bg);
  font-weight: 700;
}
.brand-text { display: flex; flex-direction: column; min-width: 0; line-height: 1.25; }
.brand-name {
  font-weight: 700;
  color: var(--sidebar-text-active);
  letter-spacing: -0.025em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.brand-subtitle {
  font-size: var(--text-xs);
  color: var(--sidebar-text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-4) var(--space-3);
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}
.nav-item {
  position: relative;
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
.nav-label { white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.nav-item:hover { background: var(--sidebar-item-hover); color: var(--sidebar-text-active); }
/* Transparent outline (not "none") so forced-colors / Windows High Contrast still draws a ring.
   The default blue focus ring is too faint on navy, so the sidebar uses a white ring. */
.nav-item:focus-visible { outline: 2px solid transparent; outline-offset: 2px; box-shadow: 0 0 0 2px var(--sidebar-text-active); }
.nav-item.is-active { background: var(--sidebar-item-active); color: var(--sidebar-item-active-text); font-weight: 600; }
/* 3px brand-red indicator bar on the active item */
.nav-item.is-active::before {
  content: '';
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 3px;
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
  background: var(--sidebar-indicator);
}
.nav-icon { flex-shrink: 0; }

.sidebar-footer {
  padding: var(--space-3);
  border-top: 1px solid var(--sidebar-border);
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}
.collapse-btn {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-height: 40px;
  padding: 0 var(--space-3);
  border: 0;
  border-radius: var(--radius-md);
  background: transparent;
  color: var(--sidebar-text-muted);
  font: inherit;
  cursor: pointer;
  transition: background var(--duration) var(--ease), color var(--duration) var(--ease);
}
.collapse-btn svg { transition: transform var(--duration) var(--ease); flex-shrink: 0; }
.collapse-btn:hover { background: var(--sidebar-item-hover); color: var(--sidebar-text-active); }
.collapse-btn:focus-visible { outline: 2px solid transparent; outline-offset: 2px; box-shadow: 0 0 0 2px var(--sidebar-text-active); }

.sidebar-backdrop { display: none; }

/* Desktop collapsed: icons centered, labels hidden but link keeps aria-label/title */
@media (min-width: 1024px) {
  .sidebar.is-collapsed .brand-text,
  .sidebar.is-collapsed .nav-label,
  .sidebar.is-collapsed .collapse-label { display: none; }
  .sidebar.is-collapsed .sidebar-brand { justify-content: center; padding: 0; }
  .sidebar.is-collapsed .nav-item,
  .sidebar.is-collapsed .collapse-btn { justify-content: center; padding: 0; }
}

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
  .nav-item { min-height: 44px; }
  .collapse-btn { display: none; }
  .sidebar-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    z-index: var(--z-backdrop);
    background: rgba(15, 23, 42, 0.4);
  }
}
</style>
