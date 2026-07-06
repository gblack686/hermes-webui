"""Static registration guard for the shell-only `/docs` panel (WebUI command
center Phase 2).

The docs panel is SHELL ONLY (D1 dashboard data-plane ADR): the fork core adds a
nav button, a sidebar panel-view, a main-view mount, and a thin `static/docs.js`
that renders a generic empty state and delegates to the gbauto-dashboard
extension via `window.gbautoDocs.mount(el)`. It must never talk to the sidecar or
parse markdown itself — those live in the monorepo extension. These assertions
lock the wiring (panel registered, lazy-load dispatch present, delegation intact)
without booting a server, mirroring test_kanban_ui_static.py.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
INDEX = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
PANELS = (ROOT / "static" / "panels.js").read_text(encoding="utf-8")
DOCS = (ROOT / "static" / "docs.js").read_text(encoding="utf-8")


def test_docs_registered_in_main_view_panels():
    m = re.search(r"const MAIN_VIEW_PANELS = \[([^\]]+)\];", PANELS)
    assert m, "MAIN_VIEW_PANELS should define main-view panels"
    panels = m.group(1)
    assert "'docs'" in panels, "docs must be a registered main-view panel"
    # 'docs' is distinct from the pre-existing 'documents' artifact gallery.
    assert "'documents'" in panels


def test_docs_has_rail_and_mobile_nav_buttons():
    # Both the desktop rail and the mobile sidebar-nav carry a data-panel="docs".
    assert INDEX.count('data-panel="docs"') >= 2
    assert 'data-label="Docs"' in INDEX
    assert "switchPanel('docs',{fromRailClick:true})" in INDEX


def test_docs_has_sidebar_panel_and_main_view_mount():
    assert '<div class="panel-view" id="panelDocs">' in INDEX
    assert '<div id="mainDocs" class="main-view">' in INDEX
    assert 'id="docsContent"' in INDEX


def test_switch_panel_lazy_loads_docs():
    assert "if (nextPanel === 'docs' && typeof loadDocs === 'function') await loadDocs();" in PANELS


def test_docs_module_is_loaded_after_panels():
    assert 'static/docs.js?v=__WEBUI_VERSION__' in INDEX
    assert INDEX.index('static/panels.js') < INDEX.index('static/docs.js')


def test_docs_shell_delegates_to_extension_and_is_data_free():
    # Delegates to the extension-provided global and exposes loadDocs.
    assert "window.gbautoDocs" in DOCS
    assert ".mount(" in DOCS
    assert "window.loadDocs = loadDocs" in DOCS
    # SHELL ONLY (D1): no sidecar fetches or gbauto route strings in fork core.
    assert "127.0.0.1:8791" not in DOCS
    assert "/api/gbauto" not in DOCS
    assert "fetch(" not in DOCS
