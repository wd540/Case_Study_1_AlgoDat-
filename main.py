import streamlit as st
import ui_devices
import ui_users
from database import DatabaseConnector

@st.dialog("Alles zurücksetzen")
def confirm_reset(devices_table, users_table):
    st.warning(
        "Alle Benutzer und Geräte werden gelöscht."
               "Möchtest du fortfahren?"
    )
    if st.button("Ja, zurücksetzen", key="confirm_reset"):
        devices_table.truncate()
        users_table.truncate()
        st.session_state.clear()
        st.rerun()
    if st.button("Nein, Abbrechen", key="cancel_reset"):
        st.rerun()


st.set_page_config(
    page_title="Hochschul-Geräteverwaltung",
    layout="wide"
)


st.title("Hochschul-Geräteverwaltung")

connector = DatabaseConnector()
devices_table = connector.get_table("devices")
users_table = connector.get_table("users")

tab_devices, tab_users = st.tabs(["Geräteverwaltung", "Benutzerverwaltung"])

with tab_devices:
    ui_devices.run(devices_table, users_table)

with tab_users:
    ui_users.run(users_table, devices_table)

st.divider()
if st.button("Alles zurücksetzen", key="open_reset"):
    confirm_reset(devices_table, users_table)