import streamlit as st


@st.dialog("Gerät entfernen")
# Pop-Up-Fenster, wenn Gerät gelöscht wird
def confirm_delete_device(device_id):
    st.write(f"Möchtest du das Gerät wirklich entfernen?")
    if st.button("Ja, entfernen", key="confirm_device_delete"):
        for device in st.session_state.devices:
            if device["Geräte-ID"] == device_id:
                st.session_state.devices.remove(device)
                break
        st.session_state.device_massage = f"Gerät {device_id} wurde entfernt."
        st.rerun()

    if st.button("Abbrechen", key="cancel_device_delete"):
        st.rerun()


def run():
    if "next_device_id" not in st.session_state:
        st.session_state.next_device_id = 1

    device_prefixes = {"3D-Drucker": "3DP", "Laser-Cutter": "LAS", "Oszilloskop": "OSZ", "Lötstation": "LOT"}
    if "devices" not in st.session_state:
        st.session_state.devices = []

    st.header("Geräteverwaltung")

    if "device_message" in st.session_state:
        st.success(st.session_state.pop("device_message"))

    tab_create, tab_edit = st.tabs(["Gerät hinzufügen", "Gerät ändern"])
    

    
    with tab_create:
        device_type = st.selectbox("Gerätetyp", options=["3D-Drucker", "Laser-Cutter", "Oszilloskop", "Lötstation"], index=None, placeholder="Bitte Gerätetyp auswählen.")

        users = st.session_state.get("users", [])

        if users:
            user_emails = []

            for user in users:
                user_emails.append(user["E-Mail"])

            responsible_user = st.selectbox("Verantwortliche Person", options=user_emails, index=None, placeholder="Bitte verantwortliche Person auswählen")

            if st.button("Gerät anlegen"):
                if device_type == None:
                    st.error("Bitte Gerätetyp auswählen.")
                elif responsible_user == None:
                    st.error("Bitte eine Verantwortliche Person auswählen!")
                else:
                    prefix = device_prefixes[device_type]
                    nummer = st.session_state.next_device_id
                    device_id = f"{prefix}-{nummer:04d}"

                    new_device = {"Geräte-ID": device_id, "Gerätetyp": device_type, "Verantwortlich": responsible_user}
                    st.session_state.devices.append(new_device)
                    st.session_state.next_device_id += 1
                    st.success(f"Gerät {device_id} wurde angelegt.")

        else:
            st.info("Bitte zuerst einen Benutzer anlegen.")

    with tab_edit:
        if st.session_state.devices:
            device_ids = []

            for device in st.session_state.devices:
                device_ids.append(device["Geräte-ID"])

            selected_device_id = st.selectbox("Gerät auswählen", options=device_ids, index=None, placeholder="Bitte ein Gerät auswählen", key="edit_device_selection")

            if selected_device_id != None:
                for device in st.session_state.devices:
                    if device["Geräte-ID"] == selected_device_id:
                        st.write("Gerätetyp:", device["Gerätetyp"])
                        st.write("Bisher verantwortlich:", device["Verantwortlich"])

                        available_emails = []
                        for user in st.session_state.get("users", []):
                            available_emails.append(user["E-Mail"])

                        if available_emails:
                            new_responsible_user = st.selectbox("Neue verantwortliche Person", options=available_emails, index=None, placeholder="Bitte Person auswählen!", key= f"edit_responsible_{selected_device_id}")

                            if st.button("Änderungen speichern", key="save_device_changes"):
                                if new_responsible_user == None:
                                    st.error("Bitte Person auswählen!")
                                else:
                                    device["Verantwortlich"] = new_responsible_user
                                    st.session_state.device_message = "Verantwortliche Person wurde geändert."
                                    st.rerun()
                        else:
                            st.info("Bitte zuerst einen Benutzer anlegen!")

                        if st.button("Gerät entfernen", key=f"delete_{selected_device_id}"):
                            confirm_delete_device(selected_device_id)
                        break
        
        else:
            st.info("Bitte zuerst ein Gerät anlegen.")


    st.subheader("Vorhandene Geräte")
    if st.session_state.devices:
        st.table(st.session_state.devices)
    else:
        st.info("Noch keine Geräte vorhanden.")
