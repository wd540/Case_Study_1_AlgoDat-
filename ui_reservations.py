"""Reservierungsverwaltung der Hochschul-Geräteverwaltung.

Einbindung in main.py (nur als Hinweis, main.py wird NICHT verändert):
    reservations_table = connector.get_table("reservations")
    ui_reservations.run(devices_table, users_table, reservations_table)

Reservierungsintervalle sind einschließlich Start- und Enddatum.
Für eine lokale TinyDB-Anwendung gedacht; parallele Prozesse benötigen
zusätzlich eine transaktionale Sperre, um Doppelbuchungen sicher auszuschließen.
"""

from datetime import date
from uuid import uuid4

import streamlit as st
from tinydb import Query
from tinydb.table import Table

from devices import Device
from users import User


def _overlap(start_a: date, end_a: date, start_b: date, end_b: date) -> bool:
    """Zwei inklusive Zeiträume überschneiden sich."""
    return start_a <= end_b and start_b <= end_a


def create_reservation(
    devices_table: Table,
    users_table: Table,
    reservations_table: Table,
    device_id: str,
    user_id: str,
    start_date: date,
    end_date: date,
) -> None:
    """Reservierung prüfen und in der vorhandenen TinyDB speichern."""
    device = Device.find_by_attribute(devices_table, "id", device_id)
    user = User.find_by_attribute(users_table, "id", user_id)

    if device is None:
        raise ValueError("Das ausgewählte Gerät existiert nicht mehr.")
    if user is None:
        raise ValueError("Der ausgewählte Benutzer existiert nicht mehr.")
    if not device.is_active:
        raise ValueError("Das ausgewählte Gerät ist inaktiv.")
    if start_date > end_date:
        raise ValueError("Das Startdatum darf nicht nach dem Enddatum liegen.")
    if start_date < date.today():
        raise ValueError("Reservierungen in der Vergangenheit sind nicht möglich.")

    # Am End-of-Life-Datum ist das Gerät nicht mehr verfügbar.
    if device.end_of_life is not None and end_date >= device.end_of_life:
        raise ValueError("Die Reservierung muss vor dem End-of-Life-Datum enden.")

    # Der in Device gespeicherte Termin ist der nächste noch ausstehende Termin.
    # Ist die Wartung überfällig, wird bis zur Erfassung der Wartung gesperrt.
    if device.next_maintenance is not None:
        if device.next_maintenance < date.today():
            raise ValueError("Die Wartung ist überfällig. Bitte zuerst die Wartung erfassen.")
        if start_date <= device.next_maintenance <= end_date:
            raise ValueError("Der gewählte Zeitraum enthält einen Wartungstermin.")

    for existing in reservations_table.search(Query().device_id == device_id):
        existing_start = date.fromisoformat(existing["start_date"])
        existing_end = date.fromisoformat(existing["end_date"])
        if _overlap(start_date, end_date, existing_start, existing_end):
            raise ValueError("Das Gerät ist in diesem Zeitraum bereits reserviert.")

    reservations_table.insert({
        "id": str(uuid4()),
        "device_id": device_id,
        "user_id": user_id,
        "start_date": start_date.isoformat(),
        "end_date": end_date.isoformat(),
    })


def delete_reservation(reservations_table: Table, reservation_id: str) -> bool:
    return bool(reservations_table.remove(Query().id == reservation_id))


@st.dialog("Reservierung entfernen")
def confirm_delete_reservation(reservation_id: str, reservations_table: Table) -> None:
    st.write("Möchtest du diese Reservierung wirklich entfernen?")
    if st.button("Ja, entfernen", key="confirm_reservation_delete"):
        if delete_reservation(reservations_table, reservation_id):
            st.session_state.reservation_message = "Reservierung wurde entfernt."
        st.rerun()
    if st.button("Abbrechen", key="cancel_reservation_delete"):
        st.rerun()


def run(devices_table: Table, users_table: Table, reservations_table: Table) -> None:
    """Streamlit-Tab im Stil von ui_devices.run() und ui_users.run()."""
    st.header("Reservierungsverwaltung")

    if "reservation_message" in st.session_state:
        st.success(st.session_state.pop("reservation_message"))

    devices = Device.find_all(devices_table)
    users = User.find_all(users_table)
    device_names = {device.id: f"{device.device_name} ({device.id})" for device in devices}
    user_names = {user.id: f"{user.name} ({user.id})" for user in users}

    tab_create, tab_delete = st.tabs(["Reservierung hinzufügen", "Reservierung entfernen"])

    with tab_create:
        if not devices:
            st.info("Bitte zuerst ein Gerät anlegen.")
        elif not users:
            st.info("Bitte zuerst einen Benutzer anlegen.")
        else:
            with st.form("create_reservation"):
                device_id = st.selectbox(
                    "Gerät auswählen", options=list(device_names), index=None,
                    placeholder="Bitte Gerät auswählen",
                    format_func=lambda key: device_names[key],
                )
                user_id = st.selectbox(
                    "Benutzer auswählen", options=list(user_names), index=None,
                    placeholder="Bitte Benutzer auswählen",
                    format_func=lambda key: user_names[key],
                )
                start_date = st.date_input("Beginn der Reservierung", value=date.today())
                end_date = st.date_input("Ende der Reservierung", value=date.today())
                submitted = st.form_submit_button("Reservierung anlegen")

            if submitted:
                if device_id is None or user_id is None:
                    st.error("Bitte Gerät und Benutzer auswählen.")
                else:
                    try:
                        create_reservation(
                            devices_table, users_table, reservations_table,
                            device_id, user_id, start_date, end_date,
                        )
                    except ValueError as error:
                        st.error(str(error))
                    else:
                        st.session_state.reservation_message = "Reservierung wurde angelegt."
                        st.rerun()

    records = sorted(
        reservations_table.all(),
        key=lambda item: (item.get("start_date", ""), item.get("device_id", "")),
    )

    with tab_delete:
        if records:
            descriptions = {
                record["id"]: (
                    f"{device_names.get(record['device_id'], record['device_id'])} | "
                    f"{user_names.get(record['user_id'], record['user_id'])} | "
                    f"{record['start_date']} bis {record['end_date']}"
                )
                for record in records
            }
            selection = st.selectbox(
                "Reservierung auswählen", options=list(descriptions), index=None,
                placeholder="Bitte Reservierung auswählen",
                format_func=lambda key: descriptions[key],
            )
            if st.button("Reservierung entfernen", disabled=selection is None):
                confirm_delete_reservation(selection, reservations_table)
        else:
            st.info("Noch keine Reservierungen vorhanden.")

    st.subheader("Vorhandene Reservierungen")
    if records:
        st.table([{
            "Gerät": device_names.get(record["device_id"], record["device_id"]),
            "Benutzer": user_names.get(record["user_id"], record["user_id"]),
            "Beginn": date.fromisoformat(record["start_date"]).strftime("%d.%m.%Y"),
            "Ende": date.fromisoformat(record["end_date"]).strftime("%d.%m.%Y"),
        } for record in records])
    else:
        st.info("Noch keine Reservierungen vorhanden.")
