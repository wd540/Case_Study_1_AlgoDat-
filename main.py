import streamlit as st
import ui_devices
import ui_users

@st.dialog("Alles zurücksetzen")
def confirm_reset():
    st.warning(
        "Alle Benutzer und Geräte werden gelöscht."
               "Möchtest du fortfahren?"
    )
    if st.button("Ja, zurücksetzen", key="confirm_reset"):
        st.session_state.clear()
        st.rerun()
    if st.button("Nein, Abbrechen", key="cancel_reset"):
        st.rerun()


st.set_page_config(
    page_title="Hochschul-Geräteverwaltung",
    layout="wide"
)


st.title("Hochschul-Geräteverwaltung")

tab_devices, tab_users = st.tabs(["Geräteverwaltung", "Benutzerverwaltung"])

with tab_devices:
    ui_devices.run()

with tab_users:
    ui_users.run()

st.divider()
if st.button("Alles zurücksetzen", key="open_reset"):
    confirm_reset()