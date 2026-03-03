from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("DROP TABLE IF EXISTS myapp_member")
    cursor.execute("DROP TABLE IF EXISTS myapp_trainer")
    connection.commit()
    print("Dropped 'myapp_member' and 'myapp_trainer' tables if they existed.")
