import streamlit as st
from users import User

@st.dialog("Benutzer entfernen")
def confirm_delete_user(user_email):
    verantwortlich = False

    for device in st.session_state.get("devices", []):
        if device.managed_by_user_id == user_email:
            verantwortlich = True
            break

    if verantwortlich:
        st.error("Diese Person ist noch für ein Gerät verantwortlich!")
    else:
        st.write(f"Möchtest du wirklich Benutzer {user_email} entfernen?")
        if st.button("Ja, entfernen", key="confirm_use_delete"):
            for user in st.session_state.users:
                if user.id == user_email:
                    user.delete(st.session_state.users)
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
                vorhandener_benutzer = User.find_by_attribute(st.session_state.users, "id", user_email.strip())
                     
                if vorhandener_benutzer is not None:
                    st.error("E-Mail-Adresse bereits vorhanden.")
                # Wenn nicht, dann neuen Benutzer anlegen
                else:
                    neuer_benutzer = User(id=user_email.strip(), name=user_name.strip())
                    neuer_benutzer.store_data(st.session_state.users)
                    st.success("Benutzer wurde angelegt.")

                    st.rerun()

    st.subheader("Vorhandene Benutzer")

    if st.session_state.users:
            tabellendaten = []

            for user in User.find_all(st.session_state.users):
                tabellendaten.append({"Name":user.name, "E-Mail":user.id})
            st.table(tabellendaten)
    else:
         st.info("Noch keine Benutzer vorhanden")

    if st.session_state.users:
        user_emails = []

        for user in st.session_state.users:
            user_emails.append(user.id)

        selected_user_email = st.selectbox("Benutzer zum Entfernen auswählen", options=user_emails, index=None, placeholder="Bitte einen Benutzer auswählen!", key="delete_user_selection")
        if st.button("Benutzer entfernen", disabled=selected_user_email == None, key="open_delete_user"):
            confirm_delete_user(selected_user_email)