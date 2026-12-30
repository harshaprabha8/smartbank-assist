
from getpass import getpass
from src.database.connection import get_connection

try:
    password = getpass("Enter your MySQL password: ")

    connection = get_connection(password=password)

    if connection.is_connected():
        print("SUCCESS: Connected to SmartBank MySQL database!")

    connection.close()
    print("Database connection closed.")

except Exception as error:
    print("Database connection failed:", error)
