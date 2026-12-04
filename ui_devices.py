import streamlit as st
from devices import Device


@st.dialog("Gerät entfernen")
# Pop-Up-Fenster, wenn Gerät gelöscht wird
def confirm_delete_device(device_id):
    st.write(f"Möchtest du das Gerät wirklich entfernen?")
    if st.button("Ja, entfernen", key="confirm_device_delete"):
        for device in st.session_state.devices:
            if device.id == device_id:
                device.delete(st.session_state.devices)
                break
        st.session_state.device_message = f"Gerät {device_id} wurde entfernt."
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
                user_emails.append(user.id)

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

                    new_device = Device(id=device_id, device_name=device_type, managed_by_user_id=responsible_user)
                    new_device.store_data(st.session_state.devices)
                    st.session_state.next_device_id += 1
                    st.success(f"Gerät {device_id} wurde angelegt.")

        else:
            st.info("Bitte zuerst einen Benutzer anlegen.")

    with tab_edit:
        if st.session_state.devices:
            device_ids = []

            for device in st.session_state.devices:
                device_ids.append(device.id)

            selected_device_id = st.selectbox("Gerät auswählen", options=device_ids, index=None, placeholder="Bitte ein Gerät auswählen", key="edit_device_selection")

            if selected_device_id is not None:
                device = Device.find_by_attribute(st.session_state.devices, "id", selected_device_id)
                if device is not None:
                        st.write("Gerätetyp:", device.device_name)
                        st.write("Bisher verantwortlich:", device.managed_by_user_id)

                        available_emails = []
                        for user in st.session_state.get("users", []):
                            available_emails.append(user.id)

                        if available_emails:
                            new_responsible_user = st.selectbox("Neue verantwortliche Person", options=available_emails, index=None, placeholder="Bitte Person auswählen!", key= f"edit_responsible_{selected_device_id}")

                            if st.button("Änderungen speichern", key="save_device_changes"):
                                if new_responsible_user == None:
                                    st.error("Bitte Person auswählen!")
                                else:
                                    device.set_managed_by_user_id(new_responsible_user)
                                    device.store_data(st.session_state.devices)
                                    st.session_state.device_message = "Verantwortliche Person wurde geändert."
                                    st.rerun()
                        else:
                            st.info("Bitte zuerst einen Benutzer anlegen!")

                        if st.button("Gerät entfernen", key=f"delete_{selected_device_id}"):
                            confirm_delete_device(selected_device_id)
                        
        
        else:
            st.info("Bitte zuerst ein Gerät anlegen.")


    st.subheader("Vorhandene Geräte")
    if st.session_state.devices:
        tabellendaten = []

        for device in Device.find_all(st.session_state.devices):
            tabellendaten.append({"Geräte-ID": device.id, "Gerätetyp": device.device_name, "Verantwortlich": device.managed_by_user_id})
        st.table(tabellendaten)
    else:
        st.info("Noch keine Geräte vorhanden.")