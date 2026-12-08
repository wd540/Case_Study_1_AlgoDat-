from tinydb import TinyDB

class DatabaseConnector:
    def __init__(self):
        self.db = TinyDB("database.json")


    def get_table(self, name):
        return self.db.table(name)

if __name__ == "__main__":
    connector = DatabaseConnector()
    devices_table = connector.get_table("devices")
    print(devices_table.all())