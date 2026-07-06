"""Static registration guard for the shell-only /home command center (WebUI
command center Phase 3).

The /home panel keeps the chat composer + quick-launch buttons and adds three
command-center mount points (#homeReports / #homeBacklog / #homeSearch). It is
SHELL ONLY (D1 dashboard data-plane ADR): a thin `static/home.js` renders generic
empty states and delegates each mount to the gbauto-dashboard extension via
`window.gbautoHome.mountX(el)`. It must never talk to the sidecar or know a
gbauto data shape — those live in the monorepo extension. These assertions lock
the wiring without booting a server, mirroring test_docs_panel_static.py.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = (ROOT / "static" / "index.html").read_text(encoding="utf-8")
PANELS = (ROOT / "static" / "panels.js").read_text(encoding="utf-8")
HOME = (ROOT / "static" / "home.js").read_text(encoding="utf-8")


def test_home_composer_and_quick_launch_retained():
    # The command-center rework must keep the chat composer + quick-prompt chips.
    assert 'id="homeComposer"' in INDEX
    assert 'onsubmit="return homeSubmit(event)"' in INDEX
    assert 'onclick="homeQuickPrompt(this)"' in INDEX


def test_home_has_command_center_mounts():
    assert 'id="homeReports"' in INDEX
    assert 'id="homeBacklog"' in INDEX
    assert 'id="homeSearch"' in INDEX
    # Phase 5: the knowledge-graph mount point (delegated to mountGraph).
    assert 'id="homeGraph"' in INDEX
    assert 'class="home-cc"' in INDEX


def test_switch_panel_lazy_loads_home():
    assert "if (typeof loadHome === 'function') loadHome();" in PANELS


def test_home_module_is_loaded_after_panels():
    assert 'static/home.js?v=__WEBUI_VERSION__' in INDEX
    assert INDEX.index('static/panels.js') < INDEX.index('static/home.js')


def test_home_shell_delegates_to_extension_and_is_data_free():
    # Delegates to the extension-provided global and exposes loadHome.
    assert "window.gbautoHome" in HOME
    assert "mountReports" in HOME
    assert "mountBacklog" in HOME
    assert "mountSearch" in HOME
    assert "mountGraph" in HOME
    assert "window.loadHome = loadHome" in HOME
    # SHELL ONLY (D1): no sidecar fetches or gbauto route strings in fork core.
    assert "127.0.0.1:8791" not in HOME
    assert "/api/gbauto" not in HOME
    assert "fetch(" not in HOME
