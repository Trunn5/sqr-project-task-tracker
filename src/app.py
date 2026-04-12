"""Streamlit frontend for the Task Tracker API.

Provides a web UI for creating, viewing, editing,
and deleting tasks via the FastAPI backend.
"""

from typing import Any

import httpx
import streamlit as st

API: str = "http://localhost:8000"

STATUSES: list[str] = ["open", "in-progress", "done"]
PRIORITIES: list[str] = ["low", "medium", "high"]

S_CLR: dict[str, str] = {
    "open": "#22c55e",
    "in-progress": "#f59e0b",
    "done": "#3b82f6",
}
P_CLR: dict[str, str] = {
    "low": "#6b7280",
    "medium": "#f97316",
    "high": "#ef4444",
}

Task = dict[str, Any]


# -- HTTP ------------------------------------------------


def _req(
    method: str, path: str, **kw: Any,
) -> httpx.Response | None:
    """HTTP request wrapper.

    Returns the response object, or None when
    the backend is unreachable.
    """
    try:
        return httpx.request(
            method, f"{API}{path}",
            timeout=5.0, **kw,
        )
    except httpx.HTTPError:
        return None


# -- CSS -------------------------------------------------


def _css() -> None:
    """Inject CSS overrides."""
    st.markdown(
        "<style>"
        "input,textarea{"
        "padding: 10px 20px 16px !important"
        "}"
        "[data-testid='stTextInputRootElement']{"
        "height: 3rem"
        "}"
        "button[kind='primaryFormSubmit'],"
        "button[kind='primary']{"
        "background:#ef4444 !important;"
        "border-color:#ef4444 !important"
        "}"
        "</style>",
        unsafe_allow_html=True,
    )


# -- Rendering -------------------------------------------


def _badge(text: str, color: str) -> str:
    """Coloured HTML badge."""
    return (
        f"<span style='background:{color};"
        "color:#fff;padding:2px 8px;"
        "border-radius:12px;font-size:.78em;"
        f"font-weight:600'>{text}</span> "
    )


def _circle(tid: int, color: str) -> None:
    """Round number block for the task id."""
    st.markdown(
        f"<div style='"
        f"width:30px;height:30px;"
        f"border-radius:50%;"
        f"background:{color};color:#fff;"
        f"display:flex;align-items:center;"
        f"justify-content:center;"
        f"font-weight:700;font-size:.85rem"
        f"'>{tid}</div>",
        unsafe_allow_html=True,
    )


def _accent_bar(color: str) -> None:
    """Coloured strip at the top of a card."""
    st.markdown(
        f"<div style='height:4px;"
        f"background:{color};"
        "margin:-1.5rem -1rem .5rem;"
        "border-radius:8px 8px 0 0'>"
        "</div>",
        unsafe_allow_html=True,
    )


# -- Dialogs ---------------------------------------------


@st.dialog("New Task")
def _create_dialog() -> None:
    """Modal dialog for creating a new task."""
    ti = st.text_input("Title", key="md_t")
    de = st.text_area(
        "Description", height=68, key="md_d",
    )
    ss = st.selectbox(
        "Status", STATUSES, key="md_s",
    ) or STATUSES[0]
    pp = st.selectbox(
        "Priority", PRIORITIES, key="md_p",
    ) or PRIORITIES[0]
    if st.button(
        "Create", use_container_width=True,
        key="md_go",
    ):
        if not ti.strip():
            st.warning("Title required.")
            return
        r = _req("POST", "/tasks/", json={
            "title": ti.strip(),
            "description": de.strip() or None,
            "status": ss, "priority": pp,
        })
        if r and r.status_code == 201:
            st.toast("Task created.")
            st.rerun()
        else:
            st.error("Failed to create task.")


def _idx(opts: list[str], val: str) -> int:
    """Safe index lookup; returns 0 if not found."""
    return opts.index(val) if val in opts else 0


@st.dialog("Edit Task")
def _edit_dialog(t: Task) -> None:
    """Modal dialog for editing a task."""
    tid = int(t.get("id", 0))
    nt = st.text_input(
        "Title",
        value=str(t.get("title", "")),
        key="ed_t",
    )
    nd = st.text_area(
        "Description", height=68,
        value=str(t.get("description", "") or ""),
        key="ed_d",
    )
    cs = str(t.get("status", ""))
    cp = str(t.get("priority", ""))
    c1, c2 = st.columns(2)
    with c1:
        ns = st.selectbox(
            "Status", STATUSES,
            index=_idx(STATUSES, cs), key="ed_s",
        ) or STATUSES[0]
    with c2:
        np_ = st.selectbox(
            "Priority", PRIORITIES,
            index=_idx(PRIORITIES, cp),
            key="ed_p",
        ) or PRIORITIES[0]
    if st.button(
        "Save", use_container_width=True,
        key="ed_go",
    ):
        r = _req("PUT", f"/tasks/{tid}", json={
            "title": nt.strip(),
            "description": nd.strip() or None,
            "status": ns, "priority": np_,
        })
        if r and r.status_code == 200:
            st.toast("Task updated.")
            st.rerun()
        else:
            st.error("Update failed.")


# -- Card components -------------------------------------


def _quick_status(tid: int, current: str) -> None:
    """Inline status selector that auto-saves."""
    ns = st.selectbox(
        "Status", STATUSES,
        index=_idx(STATUSES, current),
        key=f"qs{tid}",
        label_visibility="collapsed",
    )
    if ns and ns != current:
        r = _req(
            "PUT", f"/tasks/{tid}",
            json={"status": ns},
        )
        if r and r.status_code == 200:
            st.toast("Status updated.")
            st.rerun()
        else:
            del st.session_state[f"qs{tid}"]
            st.toast("Failed to update status.")
            st.rerun()


def _card_content(t: Task, color: str) -> None:
    """Card body with title, description, badges,
    status selector, and action buttons.
    """
    tid = int(t.get("id", 0))
    cs = str(t.get("status", ""))
    cp = str(t.get("priority", ""))
    desc = str(t.get("description", "") or "")
    st.markdown(
        f"<div style='font-size:1.1rem;"
        f"font-weight:600;margin-bottom:.3rem'>"
        f"{t.get('title', '')}</div>",
        unsafe_allow_html=True,
    )
    if desc:
        st.markdown(
            f"<div style='color:#6b7280;"
            f"font-size:.9rem;margin-bottom:.4rem'>"
            f"{desc}</div>",
            unsafe_allow_html=True,
        )
    st.markdown(
        f"{_badge(cs, color)}"
        f"{_badge(cp, P_CLR.get(cp, '#888'))}",
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        _quick_status(tid, cs)
    with c2:
        _edit_btn(tid, t)
    with c3:
        _del_btn(tid)


def _edit_btn(tid: int, t: Task) -> None:
    """Button that opens the edit dialog."""
    if st.button(
        "Edit", key=f"e{tid}",
        use_container_width=True,
    ):
        _edit_dialog(t)


def _del_btn(tid: int) -> None:
    """Red delete button."""
    if st.button(
        "Delete", key=f"d{tid}",
        type="primary",
        use_container_width=True,
    ):
        r = _req("DELETE", f"/tasks/{tid}")
        if r and r.status_code == 204:
            st.toast("Task deleted.")
            st.rerun()
        else:
            st.toast("Failed to delete task.")


def _task_card(t: Task) -> None:
    """Number circle + bordered card with accent bar."""
    tid = int(t.get("id", 0))
    cs = str(t.get("status", ""))
    color = S_CLR.get(cs, "#888")
    left, right = st.columns([1, 12])
    with left:
        _circle(tid, color)
    with right:
        with st.container(border=True):
            _accent_bar(color)
            _card_content(t, color)


# -- Filtering -------------------------------------------


def _apply(
    data: list[Task], fs: str, fp: str,
) -> list[Task]:
    """Filter task list by status and priority."""
    if fs != "All":
        data = [
            x for x in data
            if x.get("status") == fs
        ]
    if fp != "All":
        data = [
            x for x in data
            if x.get("priority") == fp
        ]
    return data


# -- Entrypoint ------------------------------------------


def main() -> None:
    """Application entrypoint."""
    st.set_page_config(
        page_title="Task Tracker", layout="wide",
    )
    _css()
    st.title("Task Tracker")

    if st.button("+ New Task"):
        _create_dialog()

    st.divider()

    c1, c2 = st.columns(2)
    with c1:
        fs: str = st.selectbox(
            "Status", ["All"] + STATUSES, key="fs",
        ) or "All"
    with c2:
        fp: str = st.selectbox(
            "Priority", ["All"] + PRIORITIES,
            key="fp",
        ) or "All"

    r = _req("GET", "/tasks/")
    raw: list[Task] = r.json() if r else []
    shown = _apply(raw, fs, fp)

    if not shown:
        st.info("No tasks yet.")
    for t in shown:
        _task_card(t)


main()
