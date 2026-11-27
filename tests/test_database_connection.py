from sqlalchemy import text

from backend.database import engine


def test_database_connection():
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT current_database(), current_user")
        )

        database_name, username = result.fetchone()

        assert database_name == "travel_recovery"
        assert username == "travel_admin"