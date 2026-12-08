from datetime import datetime, date
from tinydb import Query
from tinydb.table import Table

class Device():
    # Class variable that is shared between all instances of the class

    # Constructor
    def __init__(self, id: str, device_name : str, managed_by_user_id : str, end_of_life: date | None = None, maintenance_interval: int = 365, maintenance_cost: float = 0.0, first_maintenance: date | None = None):
        self.id = id
        self.device_name = device_name
        # The user id of the user that manages the device
        # We don't store the user object itself, but only the id (as a key)
        self.managed_by_user_id = managed_by_user_id
        self.is_active = True
        self.creation_date = datetime.now()
        self.last_update = self.creation_date
        self.end_of_life = end_of_life
        if (first_maintenance is not None and end_of_life is not None and first_maintenance >= end_of_life):
            raise ValueError("Die erste Wartung muss vor End of Life liegen.")

        if maintenance_interval <= 0:
            raise ValueError("Wartungsintervall muss positiv sein!")
        if maintenance_cost < 0:
            raise ValueError("Kosten dürfen nicht negativ sein!")
        self.__maintenance_interval = maintenance_interval
        self.__maintenance_cost = maintenance_cost
        self.first_maintenance = first_maintenance
        self.next_maintenance = first_maintenance
        
    # String representation of the class
    def __str__(self):
        return (
            f"Device {self.id}: {self.device_name}"
            f"({self.managed_by_user_id})"
        )
    
    def __repr__(self):
        return self.__str__()
    
    def store_data(self, devices: list["Device"] | Table) -> None:
        if isinstance(devices, list):
            for index, device in enumerate(devices):
                if device.id == self.id:
                    devices[index] = self
                    return

            devices.append(self)
            return

        device_query = Query().id == self.id
        existing = devices.get(device_query)

        if existing is not None:
            stored_creation_date = existing.get("creation_date")
            if stored_creation_date is not None:
                self.creation_date = datetime.fromisoformat(stored_creation_date)

            self.last_update = datetime.now()

        devices.upsert(self.transform_into_dict(), device_query)

    def transform_into_dict(self):
        return{
            "id": self.id,
            "device_name": self.device_name,
            "managed_by_user_id": self.managed_by_user_id,
            "is_active": self.is_active,
            "creation_date": self.creation_date.isoformat(),
            "last_update": self.last_update.isoformat(),
            "end_of_life": self.end_of_life.isoformat() if self.end_of_life is not None else None,
            "maintenance_interval": self.get_maintenance_interval(),
            "maintenance_cost": self.get_maintenance_cost(),
            "first_maintenance" : self.first_maintenance.isoformat() if self.first_maintenance is not None else None,
            "next_maintenance": self.next_maintenance.isoformat() if self.next_maintenance is not None else None
        }

    
    
    def delete(self, devices: list["Device"] | Table) -> None:
        if isinstance(devices, list):
            for index, device in enumerate(devices):
                if device.id == self.id:
                    devices.pop(index)
                    return
            return

        devices.remove(Query().id == self.id)
    
    def set_managed_by_user_id(self, managed_by_user_id: str):
        """Expects `managed_by_user_id` to be a valid user id that exists in the database."""
        self.managed_by_user_id = managed_by_user_id
        self.last_update = datetime.now()

    def get_maintenance_interval(self) -> int:
        return self.__maintenance_interval

    def get_maintenance_cost(self) -> float:
        return self.__maintenance_cost

    
    # Class method that can be called without an instance of the class to construct an instance of the class
    @classmethod
    def find_by_attribute(cls, devices: list["Device"] | Table, by_attribute: str, attribute_value: str) -> "Device | None":
        for device in cls.find_all(devices):
            if getattr(device, by_attribute) == attribute_value:
                return device
        return None
        

    @classmethod
    def find_all(cls, devices: list["Device"] | Table) -> list["Device"]:
        if isinstance(devices, list):
            return devices.copy()

        return [cls.instance_from_dict(data) for data in devices.all()]

    @classmethod
    def instance_from_dict(cls, data):
        end_of_life = data.get("end_of_life")
        if end_of_life is not None:
            end_of_life = date.fromisoformat(end_of_life)
        first_maintenance = data.get("first_maintenance")
        if first_maintenance is not None:
            first_maintenance = date.fromisoformat(first_maintenance)

        device = cls(
            id = data["id"],
            device_name = data["device_name"],
            managed_by_user_id = data["managed_by_user_id"],
            end_of_life = end_of_life,
            maintenance_interval = data.get("maintenance_interval", 365),
            maintenance_cost = data.get("maintenance_cost", 0.0),
            first_maintenance = first_maintenance
        )

        device.is_active = data.get("is_active", True)

        creation_date = data.get("creation_date")
        if creation_date is not None:
            device.creation_date = datetime.fromisoformat(creation_date)

        last_update = data.get("last_update")
        if last_update is not None:
            device.last_update = datetime.fromisoformat(last_update)
        else:
            device.last_update = device.creation_date

        if "next_maintenance" in data: # weil nächste Wartung übernommen werden muss, falls es nicht übergeben wird
            next_maintenance = data["next_maintenance"]
            device.next_maintenance = date.fromisoformat(next_maintenance) if next_maintenance is not None else None

        return device