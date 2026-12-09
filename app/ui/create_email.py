import requests
import streamlit as st


def render_create_email(
    api_url: str,
    headers: dict[str, str],
    defaults: dict[str, str] | None = None,
) -> None:
    defaults = defaults or {}
    with st.container(border=True):
        with st.form("create_email_form"):
            with st.container(border=True):
                recipient_email = st.text_input(
                    "E-mail odbiorcy",
                    value=defaults.get("recipient_email", ""),
                )
            with st.container(border=True):
                body = st.text_area(
                    "Treść wiadomości",
                    value=defaults.get("body", ""),
                    height=260,
                )
            with st.container(border=True):
                submitted = st.form_submit_button(
                    "Wyślij wiadomość",
                    use_container_width=True,
                )

    if submitted:
        if not recipient_email.strip() or not body.strip():
            st.warning("Podaj odbiorcę i treść wiadomości.")
            return

        try:
            response = requests.post(
                f"{api_url}/emails",
                headers=headers,
                json={
                    "recipient_email": recipient_email.strip(),
                    "body": body.strip(),
                    "category_id": None,
                },
                timeout=10,
            )
            if not response.ok:
                try:
                    detail = response.json().get("detail", "Nie udało się wysłać wiadomości.")
                except ValueError:
                    detail = "Nie udało się wysłać wiadomości."
                st.error(str(detail))
                return

            st.success("Wiadomość została wysłana.")
            st.session_state["page"] = "inbox"
            st.rerun()
        except requests.RequestException as error:
            st.error("Nie udało się połączyć z serwerem poczty.")
            st.caption(str(error))