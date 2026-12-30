
import os
import mysql.connector


def get_connection(password=None):
    """
    Establish a connection to the SmartBank MySQL database.
    """

    connection = mysql.connector.connect(
        host=os.getenv("SMARTBANK_DB_HOST", "localhost"),
        user=os.getenv("SMARTBANK_DB_USER", "root"),
        password=password or os.getenv("SMARTBANK_DB_PASSWORD"),
        database=os.getenv("SMARTBANK_DB_NAME", "smartbank")
    )

    return connection
