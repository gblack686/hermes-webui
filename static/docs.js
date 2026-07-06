/* Docs panel — SHELL ONLY (D1 dashboard data-plane ADR).
 *
 * The fork core carries no gbauto data logic: this module never talks to the
 * sidecar, never parses markdown, and never knows a vault path. It renders a
 * generic empty state and, when the gbauto-dashboard extension is installed,
 * delegates the entire mount to `window.gbautoDocs.mount(el)`. The extension
 * owns the sidecar fetch, the markdown renderer, the sidebar tree, and the
 * aura-token styling.
 *
 * Contract with the extension:
 *   window.gbautoDocs = { mount(el, opts) }  // el = #docsContent, opts.force = bool
 * The extension is expected to (re)render into `el`. If it is absent or throws,
 * we fall back to the shell empty state so the panel is never blank.
 */
(function () {
  'use strict';

  function _docsMountEl() {
    return (typeof $ === 'function' && $('docsContent')) || document.getElementById('docsContent');
  }

  function _renderEmptyState(el) {
    el.innerHTML =
      '<div class="gbhub-empty docs-empty-state">' +
      '<h2>Docs</h2>' +
      '<p class="gbhub-muted">Vault system docs are served by the ' +
      '<strong>gbauto-dashboard</strong> extension. Enable the extension and its ' +
      'loopback sidecar to browse the docs library here.</p>' +
      '</div>';
  }

  // Called by switchPanel('docs') and by the Refresh button. Idempotent: safe to
  // call repeatedly. Re-checks window.gbautoDocs each time so a late-loading
  // extension takes over on the next panel switch / refresh.
  function loadDocs(force) {
    var el = _docsMountEl();
    if (!el) return;
    var ext = window.gbautoDocs;
    if (ext && typeof ext.mount === 'function') {
      try {
        ext.mount(el, { force: !!force });
        return;
      } catch (_e) {
        // Extension failed to mount — degrade to the shell empty state.
      }
    }
    _renderEmptyState(el);
  }

  // Expose as a global so panels.js switchPanel() (`typeof loadDocs === 'function'`)
  // and the panel's inline onclick handlers can reach it.
  window.loadDocs = loadDocs;
})();
