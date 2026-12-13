"""Wartungsverwaltung der Hochschul-Geräteverwaltung.

Einbindung in main.py (nur als Hinweis, main.py wird NICHT verändert):
    maintenance_table = connector.get_table("maintenance_history")
    ui_maintenance.run(devices_table, maintenance_table)

Die geplanten Termine, Intervalle und geschätzten Kosten bleiben im
vorhandenen Device-Modell. Nur tatsächlich ausgeführte Wartungen werden
zusätzlich in der TinyDB-Tabelle 'maintenance_history' gespeichert.
"""

from datetime import date, timedelta
from uuid import uuid4

import streamlit as st
from tinydb import Query
from tinydb.table import Table

from devices import Device


def _history(maintenance_table: Table, device_id: str) -> list[dict]:
    return maintenance_table.search(Query().device_id == device_id)


def last_maintenance(maintenance_table: Table, device_id: str) -> date | None:
    entries = _history(maintenance_table, device_id)
    if not entries:
        return None
    return max(date.fromisoformat(record["date"]) for record in entries)


def total_maintenance_cost(maintenance_table: Table, device_id: str) -> float:
    return round(sum(float(record["cost"]) for record in _history(maintenance_table, device_id)), 2)


def record_maintenance(
    devices_table: Table,
    maintenance_table: Table,
    device_id: str,
    completed_on: date,
    actual_cost: float,
) -> None:
    """Wartung protokollieren und nächsten Termin im Device aktualisieren."""
    device = Device.find_by_attribute(devices_table, "id", device_id)
    if device is None:
        raise ValueError("Das ausgewählte Gerät existiert nicht mehr.")
    if not isinstance(completed_on, date):
        raise ValueError("Bitte ein gültiges Wartungsdatum angeben.")
    if completed_on > date.today():
        raise ValueError("Eine durchgeführte Wartung kann nicht in der Zukunft liegen.")
    if not isinstance(actual_cost, (int, float)) or not (0 <= actual_cost < float("inf")):
        raise ValueError("Wartungskosten müssen eine gültige nichtnegative Zahl sein.")
        raise ValueError("Wartungskosten dürfen nicht negativ sein.")
    previous_date = last_maintenance(maintenance_table, device_id)
    if previous_date is not None and completed_on <= previous_date:
        raise ValueError("Das Wartungsdatum muss nach der zuletzt erfassten Wartung liegen.")
    if completed_on < device.creation_date.date():
        raise ValueError("Wartungsdatum liegt vor dem Anlegen des Geräts.")
    if device.end_of_life is not None and completed_on >= device.end_of_life:
        raise ValueError("Nach dem End-of-Life-Datum ist keine Wartung mehr möglich.")

    # Gerätespezifisches Intervall ist laut Device-Klasse in Tagen gespeichert.
    following_date = completed_on + timedelta(days=device.get_maintenance_interval())
    if device.end_of_life is not None and following_date >= device.end_of_life:
        device.next_maintenance = None
    else:
        device.next_maintenance = following_date

    device.store_data(devices_table)
    maintenance_table.insert({
        "id": str(uuid4()),
        "device_id": device_id,
        "date": completed_on.isoformat(),
        "cost": round(float(actual_cost), 2),
    })


def expected_costs_by_quarter(
    devices: list[Device],
) -> tuple[dict[str, float], list[dict[str, str | float]]]:
    today = date.today()
    current_quarter = (today.month - 1) // 3 + 1
    next_quarter = current_quarter % 4 + 1
    next_year = today.year + (1 if current_quarter == 4 else 0)

    current_label = f"Q{current_quarter} {today.year}"
    next_label = f"Q{next_quarter} {next_year}"

    next_quarter_start = date(next_year, 3 * next_quarter - 2, 1)
    if next_quarter == 4:
        forecast_end = date(next_year + 1, 1, 1)
    else:
        forecast_end = date(next_year, 3 * next_quarter + 1, 1)

    totals = {current_label: 0.0, next_label: 0.0}
    costs_by_device = []

    for device in devices:
        costs = {current_label: 0.0, next_label: 0.0}
        planned_date = device.next_maintenance

        if planned_date is not None:
            interval = timedelta(days=device.get_maintenance_interval())
            end = min(forecast_end, device.end_of_life or forecast_end)

            while planned_date < end:
                if planned_date >= today:
                    label = current_label if planned_date < next_quarter_start else next_label
                    costs[label] += device.get_maintenance_cost()

                planned_date += interval

        totals[current_label] += costs[current_label]
        totals[next_label] += costs[next_label]
        costs_by_device.append({"Name": device.device_name, **costs})

    return totals, costs_by_device


def run(devices_table: Table, maintenance_table: Table) -> None:
    """Streamlit-Tab im Stil der bestehenden Geräteverwaltung."""
    st.header("Wartungsverwaltung")

    if "maintenance_message" in st.session_state:
        st.success(st.session_state.pop("maintenance_message"))

    devices = Device.find_all(devices_table)
    if not devices:
        st.info("Bitte zuerst ein Gerät anlegen.")
        return

    st.subheader("Wartungsübersicht")
    data = []
    for device in devices:
        latest = last_maintenance(maintenance_table, device.id)
        if device.end_of_life is not None and date.today() >= device.end_of_life:
            status = "End of Life erreicht"
        elif device.next_maintenance is None:
            status = "Kein Termin hinterlegt"
        elif device.next_maintenance < date.today():
            status = "Wartung überfällig"
        elif device.next_maintenance == date.today():
            status = "Wartung heute"
        else:
            status = "Wartung geplant"

        data.append({
            "Geräte-ID": device.id,
            "Gerätetyp": device.device_name,
            "Status": status,
            "Letzte Wartung": latest.strftime("%d.%m.%Y") if latest else "Nicht vorhanden",
            "Nächste Wartung": (
                device.next_maintenance.strftime("%d.%m.%Y")
                if device.next_maintenance else "Nicht festgelegt"
            ),
            "End of Life": (
                device.end_of_life.strftime("%d.%m.%Y")
                if device.end_of_life else "Nicht festgelegt"
            ),
            "Wartungsintervall (Tage)": device.get_maintenance_interval(),
            "Kosten pro Wartung (€)": f"{device.get_maintenance_cost():.2f}",
            "Gesamte Wartungskosten (€)": f"{total_maintenance_cost(maintenance_table, device.id):.2f}",
        })
    st.table(data)

    st.subheader("Durchgeführte Wartung eintragen")
    device_labels = {device.id: f"{device.device_name} ({device.id})" for device in devices}
    with st.form("record_maintenance"):
        selected_device = st.selectbox(
            "Gerät auswählen", options=list(device_labels), index=None,
            placeholder="Bitte Gerät auswählen",
            format_func=lambda key: device_labels[key],
        )
        completed_on = st.date_input("Datum der Wartung", value=date.today())
        actual_cost = st.number_input(
            "Tatsächliche Wartungskosten in Euro", min_value=0.0,
            value=0.0, step=10.0, format="%.2f",
        )
        submitted = st.form_submit_button("Wartung eintragen")
    if submitted:
        if selected_device is None:
            st.error("Bitte zuerst ein Gerät auswählen.")
        else:
            try:
                record_maintenance(
                    devices_table, maintenance_table, selected_device,
                    completed_on, actual_cost,
                )
            except ValueError as error:
                st.error(str(error))
            else:
                st.session_state.maintenance_message = (
                    "Wartung wurde erfasst und der nächste Termin aktualisiert."
                )
                st.rerun()

    totals, costs_by_device = expected_costs_by_quarter(devices)

    st.subheader("Erwartete Wartungskosten")
    st.table([{
        quarter: f"{cost:.2f} €".replace(".", ",")
        for quarter, cost in totals.items()
    }])

    st.subheader("Kosten je Gerät in Euro")
    st.table([
        {
            "Name": row["Name"],
            **{
                quarter: f"{row[quarter]:.2f}".replace(".", ",")
                for quarter in totals
            },
        }
        for row in costs_by_device
    ])


    st.subheader("Wartungshistorie")
    device_ids = {device.id for device in devices}
    history = sorted(
        (record for record in maintenance_table.all() if record.get("device_id") in device_ids),
        key=lambda record: record["date"], reverse=True,
    )
    if history:
        st.table([{
            "Geräte-ID": record["device_id"],
            "Datum": date.fromisoformat(record["date"]).strftime("%d.%m.%Y"),
            "Kosten (€)": f"{float(record['cost']):.2f}",
        } for record in history])
    else:
        st.info("Noch keine Wartungen dokumentiert.")
