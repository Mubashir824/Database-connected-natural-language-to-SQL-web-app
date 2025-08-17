from langchain_community.utilities import SQLDatabase


class DatabaseConnector:
    def __init__(self, db_type, db_path=None, user=None, password=None, host=None, port=None, db_name=None):
        self.db_type = db_type.strip().lower()
        self.db_path = db_path
        self.user = user
        self.password = password
        self.host = host
        self.port = port
        self.db_name = db_name
        self.uri = None
        self.db = None

    def build_uri(self):
        """Build SQLAlchemy connection URI based on database type and credentials."""
        if self.db_type == "sqlite":
            if not self.db_path:
                raise ValueError("SQLite requires a file path.")
            self.uri = f"sqlite:///{self.db_path}"

        elif self.db_type == "postgresql":
            if not all([self.user, self.password, self.host, self.db_name]):
                raise ValueError("PostgreSQL requires user, password, host, and database name.")
            port = self.port or "5432"
            host = self.host.strip()
            self.uri = f"postgresql://{self.user}:{self.password}@{self.host}:{port}/{self.db_name}"


        elif self.db_type == "mysql":
            if not all([self.user, self.password, self.host, self.db_name]):
                raise ValueError("MySQL requires user, password, host, and database name.")
            port = str(self.port or "3306")
            # strip spaces!
            host = self.host.strip()
            print(f"🔍 host='{self.host}' user='{self.user}' db='{self.db_name}' port='{self.port}'")

            self.uri = f"mysql+pymysql://{self.user}:{self.password}@{host}:{port}/{self.db_name}"



        else:
            raise ValueError("Unsupported database type.")

    def connect(self):
        """Connect to the database and return SQLDatabase instance."""
        self.build_uri()
        self.db = SQLDatabase.from_uri(self.uri)
        print(f"✅ Connected to {self.db_type} database successfully!")
        return self.db


# Example usage:
if __name__ == "__main__":
    connector = DatabaseConnector(
        db_type="sqlite",
        db_path="resume_data.db"
    )
    db = connector.connect()
