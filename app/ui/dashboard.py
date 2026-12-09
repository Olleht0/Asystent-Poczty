import os

import requests
import streamlit as st

from login import render_login

API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

st.set_page_config(
    page_title="Email Assistant",
    page_icon="📧",
    layout="wide",
)

st.title("📧 Email Assistant")
st.caption("Inteligentny asystent poczty elektronicznej")

if not st.session_state.get("auth_token"):
    render_login(API_URL)
    st.stop()

with st.sidebar:
    st.caption(f"Zalogowano jako {st.session_state['user_email']}")
    if st.button("Wyloguj"):
        try:
            logout_response = requests.post(
                f"{API_URL}/auth/logout",
                headers={
                    "Authorization": f"Bearer {st.session_state['auth_token']}"
                },
                timeout=10,
            )
            if logout_response.status_code not in (200, 401):
                logout_response.raise_for_status()
        except requests.RequestException as error:
            st.error("Nie udało się unieważnić sesji na serwerze.")
            st.caption(str(error))
        else:
            st.session_state.pop("auth_token", None)
            st.session_state.pop("user_email", None)
            st.rerun()

tab1, tab2 = st.tabs([
    "📥 Skrzynka odbiorcza",
    "➕ Dodaj wiadomość",
])

with tab1:
    st.subheader("Odebrane wiadomości")

    try:
        response = requests.get(
            f"{API_URL}/emails",
            headers={
                "Authorization": f"Bearer {st.session_state['auth_token']}"
            },
            timeout=10,
        )
        response.raise_for_status()
        emails = response.json()

        if not emails:
            st.info("Brak wiadomości w bazie danych.")

        for email in emails:
            with st.expander(
                f"📩 Od: {email['sender_email']} → Do: {email['recipient_email']}"
            ):
                st.write(f"**Od:** {email['sender_email']}")
                st.write(f"**Do:** {email['recipient_email']}")
                st.write(
                    f"**Data:** {email['received_at']}"
                )
                st.divider()
                st.write(email["body"])

                # Analiza i szkic odpowiedzi są oddzielnymi operacjami.
                for action, label in (("analysis", "🤖 Analizuj przez AI"),
                                      ("reply", "Przygotuj odpowiedź")):
                    if st.button(label, key=f"{action}_{email['email_id']}"):
                        try:
                            with st.spinner("Przetwarzanie wiadomości..."):
                                ai_response = requests.post(
                                    f"{API_URL}/emails/{email['email_id']}/{action}",
                                    headers={"Authorization": f"Bearer {st.session_state['auth_token']}"},
                                    timeout=int(os.getenv("AI_REQUEST_TIMEOUT", "400")),
                                )
                                ai_response.raise_for_status()
                            result = ai_response.json()
                            if action == "analysis":
                                st.write(f"Kategoria: {result['category']}")
                                st.write(f"Priorytet: {result['priority']}")
                                st.write(f"Pewność deklarowana: {result['confidence']}")
                                if result["suspicious_content"]:
                                    st.warning("Model wykrył podejrzaną treść.")
                                st.text(result["summary"])
                                for task in result["tasks"]:
                                    st.text(f"Zadanie: {task['body']} | Termin: {task['due_date'] or 'brak'}")
                            else:
                                st.text(result["reply"])
                        except requests.RequestException:
                            st.error("Nie udało się wykonać operacji AI.")

    except requests.RequestException as error:
        st.error(
            "Nie udało się połączyć z FastAPI. "
            "Sprawdź, czy backend działa."
        )
        st.caption(str(error))

with tab2:
    st.subheader("Nowa wiadomość testowa")

    with st.form("email_form"):
        recipient_email = st.text_input("E-mail odbiorcy")
        body = st.text_area("Treść wiadomości")

        submitted = st.form_submit_button(
            "Zapisz wiadomość"
        )

        if submitted:
            if not recipient_email.strip() or not body.strip():
                st.warning("Wypełnij wszystkie pola.")
            else:
                try:
                    response = requests.post(
                        f"{API_URL}/emails",
                        headers={
                            "Authorization": f"Bearer {st.session_state['auth_token']}"
                        },
                        json={
                            "recipient_email": recipient_email,
                            "body": body,
                        },
                        timeout=10,
                    )
                    response.raise_for_status()

                    st.success(
                        "Wiadomość została zapisana!"
                    )

                except requests.RequestException as error:
                    st.error(
                        "Nie udało się zapisać wiadomości."
                    )
                    st.caption(str(error))