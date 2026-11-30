class Settings:
    def __init__(self, db_user: str, db_password: int) -> None:
        self.db_user = db_user
        self.db_password = db_password

        self.base_url = f"{db_user}/{db_password}"


obj = Settings("noufal", 9238)


print(obj.base_url)
