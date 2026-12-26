import streamlit as st
from services.reply_generator import generate_reply
from services.analysis import analyze_email, summarize_email

@st.dialog("Treść wiadomości", width="large")
def render_email_dialog(email: dict) -> None:
    with st.container(border=True):
        st.subheader(email.get("subject") or "(Bez tematu)")
        st.caption(
            f"Od: {email['sender_email']}  |  "
            f"Data: {email['received_at']}"
        )
        st.write(email["body"])

    with st.container(border=True):
        analysis_column, summary_column = st.columns(2)
        if analysis_column.button("Analizuj", key=f"analyze_{email['email_id']}"):
            try:
                st.session_state[f"analysis_{email['email_id']}"] = analyze_email(email["body"])
            except RuntimeError as error:
                st.error(str(error))
        if summary_column.button("Podsumuj", key=f"summarize_{email['email_id']}"):
            try:
                st.session_state[f"summary_{email['email_id']}"] = summarize_email(email["body"])
            except RuntimeError as error:
                st.error(str(error))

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
            try:
                st.session_state[reply_key] = generate_reply(email)
            except RuntimeError as error:
                st.error(str(error))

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
                    "subject": (
                        email.get("subject")
                        if str(email.get("subject", "")).lower().startswith("re:")
                        else f"Re: {email.get('subject') or 'Wiadomość'}"
                    ),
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