import streamlit as st
from services.reply_generator import generate_reply
from services.summarizer import _summarize_email
from services.classifier import _analyze_email

@st.dialog("Treść wiadomości", width="large")
def render_email_dialog(email: dict) -> None:
    with st.container(border=True):
        st.caption(
            f"Od: {email['sender_email']}  |  "
            f"Data: {email['received_at']}"
        )
        st.write(email["body"])

    with st.container(border=True):
        analysis_column, summary_column = st.columns(2)
        if analysis_column.button("Analizuj", key=f"analyze_{email['email_id']}"):
            st.session_state[f"analysis_{email['email_id']}"] = _analyze_email(email["body"])
        if summary_column.button("Podsumuj", key=f"summarize_{email['email_id']}"):
            st.session_state[f"summary_{email['email_id']}"] = _summarize_email(email["body"])

    analysis = st.session_state.get(f"analysis_{email['email_id']}")
    summary = st.session_state.get(f"summary_{email['email_id']}")
    if analysis:
        with st.container(border=True):
            st.subheader("Analiza")
            st.write(analysis)
    if summary:
        with st.container(border=True):
            st.subheader("Podsumowanie")
            st.write(summary)

    with st.container(border=True):
        st.subheader("Odpowiedź")
        reply_key = f"reply_{email['email_id']}"
        if st.button("Generuj odpowiedź", key=f"generate_{email['email_id']}"):
            st.session_state[reply_key] = generate_reply(email)

        reply = st.text_area(
            "Treść odpowiedzi",
            key=reply_key,
            height=180,
        )

        send_column, close_column = st.columns(2)
        if send_column.button(
            "Wyślij odpowiedź",
            key=f"send_{email['email_id']}",
            use_container_width=True,
        ):
            if not reply.strip():
                st.warning("Wpisz treść odpowiedzi.")
            else:
                st.session_state["compose_email"] = {
                    "recipient_email": email["sender_email"],
                    "body": reply,
                }
                st.session_state["page"] = "create"
                st.rerun()
        if close_column.button(
            "Zamknij",
            key=f"close_{email['email_id']}",
            use_container_width=True,
        ):
            st.session_state.pop("selected_email_id", None)
            st.rerun()