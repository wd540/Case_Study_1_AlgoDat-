class User:
    def __init__(self, id, name) -> None:
        """Create a new user based on the given name and id"""
        self.name = name
        self.id = id

    def store_data(self, users: list)-> None:
        """Save the user to the database"""
        for index, user in enumerate(users):
            if user.id == self.id:
                users[index] = self
                return
        users.append(self)

    def delete(self, users: list) -> None:
        """Delete the user from the database"""
        for index, user in enumerate(users):
            if user.id == self.id:
                users.pop(index)
                return
    
    def __str__(self):
        return f"User {self.id} - {self.name}"
    
    def __repr__(self):
        return self.__str__()
    
    @staticmethod
    def find_all(users: list) -> list:
        """Find all users in the database"""
        return users.copy()

    @classmethod
    def find_by_attribute(cls, users: list, by_attribute : str, attribute_value : str) -> 'User'|None:
        """From the matches in the database, select the user with the given attribute value"""
        for user in users:
            if getattr(user, by_attribute) == attribute_value:
                return user
        return None


if __name__ == "__main__":
    test_users = [User("anna@mci.edu", "Anna Muster"), User("max@mci.edu", "Max Muster")]

    print(User.find_all(test_users))

    gefunden = User.find_by_attribute(test_users, "id", "anna@mci.edu")
    print("Gefunden:", gefunden)
    
    neuer_user = User("ben@mci.edu", "Ben Beispiel")
    neuer_user.store_data(test_users)
    print("Nach dem Hinzufügen:", test_users)
    geaenderter_user = User("ben@mci.edu", "Benjamin Beispiel")
    geaenderter_user.store_data(test_users)
    print("Nach dem Aktualisieren:", test_users)

    geaenderter_user.delete(test_users)
    print("Nach dem Löschen:", test_users)