print("DB TEST STARTED")

import mysql.connector

try:
    connection = mysql.connector.connect(
        host="127.0.0.1",
        port=3306,
        user="root",
        password="Hariii143@",
        database="Smartdrives"
    )

    print("DATABASE CONNECTED SUCCESSFULLY!")
    connection.close()

except Exception as e:
    print("DATABASE ERROR:", e)

input("Press Enter to exit...")