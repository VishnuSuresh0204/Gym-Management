import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

from django.db import connection
from myapp.models import Login

def check_data():
    with connection.cursor() as cursor:
        print("--- Table: auth_user ---")
        try:
            cursor.execute("SELECT id, username FROM auth_user")
            print(cursor.fetchall())
        except Exception as e:
            print(f"Error: {e}")

        print("\n--- Table: myapp_login ---")
        try:
            cursor.execute("SELECT id, username, user_type FROM myapp_login")
            print(cursor.fetchall())
        except Exception as e:
            print(f"Error: {e}")

        print("\n--- Table: django_admin_log ---")
        try:
            cursor.execute("SELECT id, user_id, object_id, object_repr FROM django_admin_log")
            print(cursor.fetchall())
        except Exception as e:
            print(f"Error: {e}")

        print("\n--- FK Check for django_admin_log ---")
        try:
            cursor.execute("PRAGMA foreign_key_list('django_admin_log')")
            print(cursor.fetchall())
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    check_data()
