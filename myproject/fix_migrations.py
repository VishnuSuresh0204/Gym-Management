from django.db import connection

with connection.cursor() as cursor:
    cursor.execute("DELETE FROM django_migrations WHERE app='myapp'")
    connection.commit()
    print("Deleted migration records for 'myapp'")
    cursor.execute("SELECT * FROM django_migrations WHERE app='myapp'")
    print("Current records:", cursor.fetchall())
