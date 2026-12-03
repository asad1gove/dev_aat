import contextlib
import os
import sys
import types
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import matplotlib

matplotlib.use("Agg")
warnings.filterwarnings("ignore")


class Ctx:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def __getattr__(self, name):
        return lambda *a, **k: None


def make_fake(overrides, log):
    st = types.ModuleType("streamlit")
    sidebar = Ctx()

    def radio(label, options, **k):
        return overrides.get(label, options[0])

    def selectbox(label, options, index=0, format_func=None, **k):
        log.setdefault(label, []).append(list(options))
        return overrides.get(label, list(options)[index] if len(list(options)) else None)

    def multiselect(label, options, default=None, **k):
        return overrides.get(label, default or [])

    def checkbox(label, value=False, **k):
        return overrides.get(label, value)

    def slider(label, min_value=None, max_value=None, value=None, **k):
        return overrides.get(label, value)

    for obj in (st, sidebar):
        obj.radio, obj.selectbox, obj.multiselect, obj.checkbox, obj.slider = radio, selectbox, multiselect, checkbox, slider
    sidebar.markdown = sidebar.caption = sidebar.warning = lambda *a, **k: None
    st.sidebar = sidebar
    st.columns = lambda n, **k: [Ctx() for _ in range(n if isinstance(n, int) else len(n))]
    st.tabs = lambda names: [Ctx() for _ in names]
    st.expander = lambda *a, **k: Ctx()
    st.cache_data = lambda *a, **k: (a[0] if a and callable(a[0]) else (lambda f: f))
    for name in ["set_page_config", "title", "caption", "header", "subheader", "markdown", "write", "info", "warning", "error", "metric", "dataframe",
                 "pyplot", "plotly_chart", "download_button", "divider"]:
        setattr(st, name, lambda *a, **k: None)
    return st


def run_page(page, overrides=None):
    log = {}
    o = {"Page": page}
    o.update(overrides or {})
    sys.modules["streamlit"] = make_fake(o, log)
    for mod in ["app"]:
        sys.modules.pop(mod, None)
    with contextlib.redirect_stdout(open(os.devnull, "w")):
        import app
    return log


if __name__ == "__main__":
    pages = ["1. Overview", "2. Education & Training", "3. NEET & Gender", "4. Relationship Analysis", "5. Geographical Analysis", "6. Temporal Analysis"]
    for p in pages:
        for combo in [{}, {"Indicator": "formal"}, {"Indicator": "nonformal", "Gender": "Female"}, {"Indicator": "nonformal", "Gender": "Total"}]:
            run_page(p, combo)
        print("OK", p)
    log = run_page(pages[0], {"Indicator": "formal"})
    assert "Gender" not in log, "formal education must not offer a gender filter"
    print("OK formal indicator offers no gender filter")
    for rel in ["Formal participation vs NEET (Total)", "Gender training gap vs gender NEET gap", "Lag: formal in year t vs NEET in year t+1"]:
        run_page(pages[3], {"Relationship": rel, "Bootstrap resamples (country-level)": 200})
    print("OK relationship page variants")
