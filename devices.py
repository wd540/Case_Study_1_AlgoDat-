class Device():
    # Class variable that is shared between all instances of the class

    # Constructor
    def __init__(self, id: str, device_name : str, managed_by_user_id : str):
        self.id = id
        self.device_name = device_name
        # The user id of the user that manages the device
        # We don't store the user object itself, but only the id (as a key)
        self.managed_by_user_id = managed_by_user_id
        self.is_active = True
        
    # String representation of the class
    def __str__(self):
        return (
            f"Device {self.id}: {self.device_name}"
            f"({self.managed_by_user_id})"
        )
    
    def __repr__(self):
        return self.__str__()
    
    def store_data(self, devices: list) -> None:
        for index, device in enumerate(devices):
            if device.id == self.id:
                devices[index] = self
                return

        devices.append(self)
    
    def delete(self, devices: list) -> None:
        for index, device in enumerate(devices):
            if device.id == self.id:
                devices.pop(index)
                return

    def set_managed_by_user_id(self, managed_by_user_id: str):
        """Expects `managed_by_user_id` to be a valid user id that exists in the database."""
        self.managed_by_user_id = managed_by_user_id

    # Class method that can be called without an instance of the class to construct an instance of the class
    @classmethod
    def find_by_attribute(cls, devices: list, by_attribute: str, attribute_value: str) -> "Device | None":
        for device in devices:
            if getattr(device, by_attribute) == attribute_value:
                return device
        return None
        

    @classmethod
    def find_all(cls, devices: list) -> list:
        return devices.copy()



    
if __name__ == "__main__":
    test_device = Device(
        id="3DP-0001",
        device_name="3D-Drucker",
        managed_by_user_id="anna@mci.edu"
    )

    print(test_device)
    test_devices = []

    test_device.store_data(test_devices)
    print("Nach dem Anlegen:", test_devices)

    changed_device = Device(
        id="3DP-0001",
        device_name="3D-Drucker",
        managed_by_user_id="max@mci.edu"
    )

    changed_device.store_data(test_devices)
    print("Nach dem Aktualisieren:", test_devices)
    changed_device.delete(test_devices)

    print("Nach dem Löschen:", test_devices)
    test_device.store_data(test_devices)

    print("Alle Geräte:", Device.find_all(test_devices))
    gefunden = Device.find_by_attribute(
        test_devices,
        "id",
        "3DP-0401"
    )

    print("Gefunden:", gefunden)

    test_device.set_managed_by_user_id("max@mci.edu")

    print("Neue verantwortliche Person:", test_device.managed_by_user_id)