import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'myproject.settings')
django.setup()

from django.db import connection, transaction
from myapp.models import Login

def fix_admin_user_type():
    print("Fixing admin user type...")
    try:
        admin_user = Login.objects.get(username='admin')
        if not admin_user.user_type:
            admin_user.user_type = 'admin'
            admin_user.save()
            print("Successfully set user_type='admin' for user 'admin'.")
        else:
            print(f"User 'admin' already has user_type='{admin_user.user_type}'.")
    except Login.DoesNotExist:
        print("User 'admin' does not exist.")
    except Exception as e:
        print(f"Error fixing user_type: {e}")

def fix_admin_log_table():
    print("\nFixing django_admin_log table foreign key...")
    with connection.cursor() as cursor:
        try:
            # 1. Drop the existing table
            cursor.execute("DROP TABLE IF EXISTS django_admin_log")
            print("Dropped django_admin_log table.")

            # 2. Reset the admin app migrations
            # We use 'zero' to fake-unapply, but that might fail if dependencies exist.
            # Easier to just delete from django_migrations and re-migrate.
            cursor.execute("DELETE FROM django_migrations WHERE app='admin'")
            print("Deleted admin migration records.")

            connection.commit()
        except Exception as e:
            print(f"Error during table drop/migration reset: {e}")
            return

    # 3. Run migrations for the admin app
    print("Running migrations for 'admin' app...")
    os.system("python manage.py migrate admin")

def verify_fk():
    print("\nVerifying foreign key for django_admin_log...")
    with connection.cursor() as cursor:
        try:
            cursor.execute("PRAGMA foreign_key_list('django_admin_log')")
            fks = cursor.fetchall()
            for fk in fks:
                print(f"FK: {fk}")
            if any('myapp_login' in str(fk) for fk in fks):
                print("SUCCESS: django_admin_log now correctly references myapp_login.")
            else:
                print("WARNING: django_admin_log does not seem to reference myapp_login yet.")
        except Exception as e:
            print(f"Error during verification: {e}")

if __name__ == "__main__":
    fix_admin_user_type()
    fix_admin_log_table()
    verify_fk()
