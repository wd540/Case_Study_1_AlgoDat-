import streamlit as st

@st.dialog("Benutzer entfernen")
def confirm_delete_user(user_email):
    verantwortlich = False

    for device in st.session_state.get("devices", []):
        if device["Verantwortlich"] == user_email:
            verantwortlich = True
            break

    if verantwortlich:
        st.error("Diese Person ist noch für ein Gerät verantwortlich!")
    else:
        st.write(f"Möchtest du wirklich Benutzer {user_email} entfernen?")
        if st.button("Ja, entfernen", key="confirm_use_delete"):
            for user in st.session_state.users:
                if user["E-Mail"] == user_email:
                    st.session_state.users.remove(user)
                    break

            st.session_state.user_message = "Benutzer wurde entfernt."
            st.rerun()

    if st.button("Abbrechen", key="cancel_user_delete"):
        st.rerun()


def run():
    st.header("Benutzerverwaltung")

    if "user_message" in st.session_state:
        st.success(st.session_state.pop("user_message"))

    if "users" not in st.session_state:
        st.session_state.users = []

    with st.form("create_user", clear_on_submit=True):
        user_name = st.text_input("Name")
        user_email = st.text_input("E-Mail-Adresse")

        submitted = st.form_submit_button("Benutzer anlegen")

        if submitted:
            if not user_name.strip() or not user_email.strip():
                st.error("Bitte Name und E-Mail-Adresse eingeben!")

            elif ( # Prüfen der E-Mail-Adresse
                 user_email.strip().count("@") != 1 # genau ein @
                 or not user_email.strip().split("@")[0] # Text vor @ muss vorhanden sein
                 or "." not in user_email.strip().split("@")[-1] # hinter @ muss . sein
                 or user_email.strip().endswith(".") # darf nicht mit . aufhören
                 or " " in user_email.strip() # Leerzeichen verboten
            ):
                 st.error("Bitte gültige E-Mail-Adresse verwenden")

            else:
                email_vorhanden = False

                # Überprüfen ob E-Mail schon vorhanden ist
                for benutzer in st.session_state.users:
                     if benutzer["E-Mail"] == user_email.strip():
                          email_vorhanden = True
                          break
                     
                if email_vorhanden:
                    st.error("E-Mail-Adresse bereits vorhanden.")
                # Wenn nicht, dann neuen Benutzer anlegen
                else:
                    neuer_benutzer = {"Name": user_name.strip(), "E-Mail": user_email.strip()}
                    st.session_state.users.append(neuer_benutzer)
                    st.success("Benutzer wurde angelegt.")

                    st.rerun()

    st.subheader("Vorhandene Benutzer")

    if st.session_state.users:
            st.table(st.session_state.users)
    else:
         st.info("Noch keine Benutzer vorhanden")

    if st.session_state.users:
        user_emails = []

        for user in st.session_state.users:
            user_emails.append(user["E-Mail"])

        selected_user_email = st.selectbox("Benutzer zum Entfernen auswählen", options=user_emails, index=None, placeholder="Bitte einen Benutzer auswählen!", key="delete_user_selection")
        if st.button("Benutzer entfernen", disabled=selected_user_email == None, key="open_delete_user"):
            confirm_delete_user(selected_user_email)