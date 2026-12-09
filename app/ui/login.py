import requests
import streamlit as st

def _submit_auth_request(
    api_url: str,
    endpoint: str,
    email: str,
    password: str,
) -> None:
    """Wysyła formularz logowania lub rejestracji do backendu i zapisuje sesję.
    
    api_url: Bazowy adres API.
    
    endpoint: Nazwa operacji auth, np. login lub register.
    
    email: Adres e-mail z formularza.
    
    password: Hasło z formularza.
    
    Zwraca: Brak; aktualizuje stan sesji Streamlit albo wyświetla błąd.
    """
    try:
        response = requests.post(
            f"{api_url}/auth/{endpoint}",
            json={"email": email, "password": password},
            timeout=10,
        )
    except requests.RequestException as error:
        st.error("Nie udało się połączyć z serwerem logowania.")
        st.caption(str(error))
        return

    if not response.ok:
        try:
            detail = response.json().get("detail", "Wystąpił błąd logowania.")
        except ValueError:
            detail = "Wystąpił błąd logowania."
        st.error(str(detail))
        return

    auth_data = response.json()
    st.session_state["auth_token"] = auth_data["access_token"]
    st.session_state["user_email"] = auth_data["user"]["email"]
    st.session_state.pop("login_password", None)
    st.session_state.pop("register_password", None)
    st.session_state.pop("register_password_confirmation", None)
    st.rerun()

def render_login(api_url: str) -> None:
    """Wyświetla formularze logowania i rejestracji w interfejsie Streamlit.
    
    api_url: Bazowy adres API uwierzytelniania.
    
    Zwraca: Brak; renderuje formularze i obsługuje ich zatwierdzenie.
    """
    with st.container(border=True):
        st.subheader("Zaloguj się lub utwórz konto")

    st.subheader("Zaloguj się lub utwórz konto")
    login_column, register_column = st.columns(2, gap="large")

    with login_column:
        with st.container(border=True):
            st.markdown("### Logowanie")
            with st.form("login_form"):
                email = st.text_input("Adres e-mail", key="login_email")
                password = st.text_input(
                    "Hasło", type="password", key="login_password"
                )
                submitted = st.form_submit_button("Zaloguj się", use_container_width=True)

        if submitted:
            _submit_auth_request(api_url, "login", email, password)

    with register_column:
        with st.container(border=True):
            st.markdown("### Rejestracja")
            with st.form("register_form"):
                email = st.text_input("Adres e-mail", key="register_email")
                password = st.text_input(
                    "Hasło (co najmniej 8 znaków)",
                    type="password",
                    key="register_password",
                )
                password_confirmation = st.text_input(
                    "Powtórz hasło",
                    type="password",
                    key="register_password_confirmation",
                )
                submitted = st.form_submit_button(
                    "Utwórz konto", use_container_width=True
                )

        if submitted:
            if password != password_confirmation:
                st.error("Podane hasła nie są takie same.")
            else:
                _submit_auth_request(api_url, "register", email, password)