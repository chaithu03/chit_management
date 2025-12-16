"""
Script to clear all data from the database
"""

import sqlite3

# Connect to database
conn = sqlite3.connect('dev.db')
cursor = conn.cursor()

# List of tables in order (respecting foreign key constraints)
# Delete from child tables first, then parent tables
tables = [
    'payment',
    'payout', 
    'notification',
    'chitmembership',
    'payoutschedule',
    'chit',
    'payouttemplateitem',
    'payouttemplate',
    'user'
]

print("Clearing all data from database...")
print("=" * 60)

for table in tables:
    try:
        cursor.execute(f'DELETE FROM {table}')
        count = cursor.rowcount
        print(f"✓ Cleared {count} rows from {table}")
    except Exception as e:
        print(f"✗ Error clearing {table}: {e}")

conn.commit()

# Verify tables are empty
print("\n" + "=" * 60)
print("Verifying tables are empty:")
print("=" * 60)

for table in tables:
    try:
        cursor.execute(f'SELECT COUNT(*) FROM {table}')
        count = cursor.fetchone()[0]
        print(f"  {table}: {count} rows")
    except Exception as e:
        print(f"  {table}: Error - {e}")

conn.close()
print("\n" + "=" * 60)
print("Database cleared successfully!")
print("=" * 60)

