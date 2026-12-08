from tinydb import Query
from tinydb.table import Table


class User:
    def __init__(self, id, name) -> None:
        """Create a new user based on the given name and id"""
        self.name = name
        self.id = id

    def store_data(self, users: Table) -> None:
        user_data = {"id": self.id, "name": self.name}
        users.upsert(user_data, Query().id == self.id)

        
    def delete(self, users: Table) -> None:
        users.remove(Query().id == self.id)

        
    def __str__(self):
        return f"User {self.id} - {self.name}"
    
    def __repr__(self):
        return self.__str__()
    
    @classmethod
    def find_all(cls, users: list["User"] | Table) -> list["User"]:
        return [cls(id=data["id"], name=data["name"]) for data in users.all()]

    @classmethod
    def find_by_attribute(cls, users: Table, by_attribute: str, attribute_value: str) -> "User | None":
        for user in cls.find_all(users):
            if getattr(user, by_attribute) == attribute_value:
                return user
        return None