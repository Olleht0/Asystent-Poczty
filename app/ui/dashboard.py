import os

import requests
import streamlit as st

from login import render_login
from create_email import render_create_email
from email_details import render_email_dialog

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")
CATEGORIES = {
    "Wszystkie": None,
    "Społeczność": 2,
    "Praca": 3,
    "Spam": 4,
    "Kosz": 5,
}

st.set_page_config(
    page_title="Email Assistant",
    page_icon="📧",
    layout="wide",
    initial_sidebar_state="expanded",
)

def _auth_headers() -> dict[str, str]:
    token = st.session_state.get("auth_token")
    return {"Authorization": f"Bearer {token}"} if token else {}

def _logout() -> None:
    try:
        response = requests.post(
            f"{API_URL}/auth/logout",
            headers=_auth_headers(),
            timeout=10,
        )
        if response.status_code not in (200, 401):
            response.raise_for_status()
    except requests.RequestException as error:
        st.error("Nie udało się unieważnić sesji na serwerze.")
        st.caption(str(error))

    st.session_state.pop("auth_token", None)
    st.session_state.pop("user_email", None)
    st.rerun()

def _fetch_emails() -> list[dict] | None:
    try:
        response = requests.get(
            f"{API_URL}/emails",
            headers=_auth_headers(),
            timeout=10,
        )
        if response.status_code == 401:
            st.session_state.pop("auth_token", None)
            st.session_state.pop("user_email", None)
            st.error("Sesja wygasła. Zaloguj się ponownie.")
            st.rerun()
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        st.error("Nie udało się pobrać wiadomości.")
        st.caption(str(error))
        return None

def _render_sidebar(*, show_categories: bool = True) -> None:
    with st.sidebar:
        with st.container(border=True):
            st.subheader("Konto")
            st.caption(st.session_state.get("user_email", ""))
            if st.button("Wyloguj", use_container_width=True):
                _logout()

        with st.container(border=True):
            st.subheader("Nawigacja")
            if st.button("Skrzynka", use_container_width=True):
                st.session_state.pop("page", None)
                st.rerun()
            if st.button("Napisz wiadomość", use_container_width=True):
                st.session_state["page"] = "create"
                st.rerun()

        if show_categories:
            with st.container(border=True):
                st.subheader("Kategorie")
                for category_name in CATEGORIES:
                    selected = (
                        st.session_state.get("selected_category", "Wszystkie")
                        == category_name
                    )
                    if st.button(
                        category_name,
                        key=f"category_{category_name}",
                        use_container_width=True,
                        type="primary" if selected else "secondary",
                    ):
                        st.session_state["selected_category"] = category_name
                        st.rerun()

def _render_dashboard(emails: list[dict]) -> None:
    _render_sidebar(show_categories=True)

    st.title("Email Assistant")

    selected_category = st.session_state.get("selected_category", "Wszystkie")

    category_id = CATEGORIES[selected_category]
    filtered_emails = emails
    if category_id is not None:
        filtered_emails = [
            email
            for email in emails
            if email["category_id"] == category_id
        ]

    st.subheader(selected_category)
    if not filtered_emails:
        with st.container(border=True):
            st.info("Brak wiadomości w tej kategorii.")
        return

    table_rows = []
    for email in filtered_emails:
        preview = email["body"].strip().replace("\n", " ")
        table_rows.append(
            {
                "Od": email["sender_email"],
                "Temat": email.get("subject") or "(Bez tematu)",
                "Podgląd": preview[:180] + ("..." if len(preview) > 180 else ""),
                "Data": email["received_at"],
            }
        )

    selection = st.dataframe(
        table_rows,
        hide_index=True,
        use_container_width=True,
        on_select="rerun",
        selection_mode="single-row",
        column_config={
            "Od": st.column_config.TextColumn("Od", width="medium"),
            "Temat": st.column_config.TextColumn("Temat", width="medium"),
            "Podgląd": st.column_config.TextColumn("Podgląd", width="large"),
            "Data": st.column_config.TextColumn("Data", width="small"),
        },
    )
    selected_rows = selection["selection"]["rows"]
    if selected_rows:
        st.session_state["selected_email_id"] = (
            filtered_emails[selected_rows[0]]["email_id"]
        )

    selected_email_id = st.session_state.get("selected_email_id")
    if selected_email_id is not None:
        selected_email = next(
            (
                email
                for email in emails
                if email["email_id"] == selected_email_id
            ),
            None,
        )
        if selected_email:
            render_email_dialog(selected_email)
        else:
            st.session_state.pop("selected_email_id", None)

if not st.session_state.get("auth_token"):
    st.session_state.pop("page", None)
    render_login(API_URL)
    st.stop()

if st.session_state.get("page") == "create":
    _render_sidebar(show_categories=False)
    title_column, back_column = st.columns([5, 1])
    with title_column:
        st.title("Nowa wiadomość")
    with back_column:
        if st.button("Powrót", use_container_width=True):
            st.session_state.pop("page", None)
            st.rerun()
    render_create_email(
        API_URL,
        _auth_headers(),
        st.session_state.pop("compose_email", None),
    )
    st.stop()

emails = _fetch_emails()
if emails is not None:
    _render_dashboard(emails)