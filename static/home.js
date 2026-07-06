/* Home command center — SHELL ONLY (D1 dashboard data-plane ADR).
 *
 * The fork's /home panel keeps the chat composer + quick-launch buttons and adds
 * three command-center mount points: #homeReports, #homeBacklog, #homeSearch.
 * This module never talks to the sidecar, never fetches, and knows no gbauto
 * data shape. For each mount it renders a generic empty state and, when the
 * gbauto-dashboard extension is installed, delegates the whole mount to the
 * matching `window.gbautoHome` method:
 *   window.gbautoHome = { mountReports(el, opts), mountBacklog(el, opts),
 *                         mountSearch(el, opts), mountGraph(el, opts) } // any subset
 * (mountSearch is a Phase 4 follow-on and mountGraph a Phase 5 one; until the
 * extension provides each the shell keeps its own empty state.) If a method is
 * absent or throws, we fall back to the shell empty state so a mount is never
 * blank.
 */
(function () {
  'use strict';

  var MOUNTS = [
    {
      id: 'homeReports', method: 'mountReports', title: 'Recent reports',
      empty: 'Recent report artifacts appear here when the gbauto-dashboard ' +
        'extension and its loopback sidecar are enabled.'
    },
    {
      id: 'homeBacklog', method: 'mountBacklog', title: 'Kanban backlog',
      empty: 'The Kanban backlog strip appears here when the gbauto-dashboard ' +
        'extension and its loopback sidecar are enabled.'
    },
    {
      id: 'homeSearch', method: 'mountSearch', title: 'Search',
      empty: 'Universal search over plans, reports, and commits appears here ' +
        'when the gbauto-dashboard extension is enabled.'
    },
    {
      id: 'homeGraph', method: 'mountGraph', title: 'Knowledge graph',
      empty: 'An interactive graph of the knowledge base appears here when the ' +
        'gbauto-dashboard extension and its loopback sidecar are enabled.'
    }
  ];

  function _el(id) {
    return (typeof $ === 'function' && $(id)) || document.getElementById(id);
  }

  function _renderEmptyState(el, title, message) {
    // title/message are module-local literals, never user input.
    el.innerHTML =
      '<div class="gbhub-empty home-cc-empty">' +
      '<h3>' + title + '</h3>' +
      '<p class="gbhub-muted">' + message + '</p>' +
      '</div>';
  }

  function _mountOne(spec, force) {
    var el = _el(spec.id);
    if (!el) return;
    var ext = window.gbautoHome;
    if (ext && typeof ext[spec.method] === 'function') {
      try {
        ext[spec.method](el, { force: !!force });
        return;
      } catch (_e) {
        // Extension failed to mount — degrade to the shell empty state.
      }
    }
    _renderEmptyState(el, spec.title, spec.empty);
  }

  // Called by switchPanel('home'). Idempotent and re-checks window.gbautoHome
  // each time so a late-loading extension takes over on the next panel switch.
  function loadHome(force) {
    for (var i = 0; i < MOUNTS.length; i++) _mountOne(MOUNTS[i], force);
  }

  // Expose as a global so panels.js switchPanel() can reach it.
  window.loadHome = loadHome;
})();
