"""
Database migration script to update the schema for the new 4-agent system.
Run this once to add new columns to existing database.
"""

import sqlite3
import os

def migrate_database():
    """Migrate the database to the new schema"""
    db_path = 'diabetes_history.db'
    
    if not os.path.exists(db_path):
        print("No existing database found. New database will be created automatically.")
        return
    
    print("=" * 70)
    print("DIAPREDICT Database Migration")
    print("=" * 70)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Get existing columns
    cursor.execute("PRAGMA table_info(predictions)")
    existing_columns = [row[1] for row in cursor.fetchall()]
    print(f"\nExisting columns: {existing_columns}")
    
    # List of new columns to add
    new_columns = {
        'gender': 'TEXT',
        'confidence': 'REAL',
        'input_interpretation': 'TEXT',
        'result_explanation': 'TEXT',
        'lifestyle_recommendations': 'TEXT',
        'health_report': 'TEXT'
    }
    
    # Add missing columns
    columns_added = []
    for column_name, column_type in new_columns.items():
        if column_name not in existing_columns:
            try:
                cursor.execute(f"ALTER TABLE predictions ADD COLUMN {column_name} {column_type}")
                columns_added.append(column_name)
                print(f"✅ Added column: {column_name}")
            except sqlite3.OperationalError as e:
                print(f"⚠️  Column {column_name} already exists or error: {e}")
        else:
            print(f"⏭️  Column {column_name} already exists")
    
    # Remove pregnancies column if it exists (create new table without it)
    if 'pregnancies' in existing_columns:
        print("\n⚠️  Note: 'pregnancies' column still exists in database.")
        print("   It will be ignored by the new app. Old data is preserved.")
    
    conn.commit()
    conn.close()
    
    print("\n" + "=" * 70)
    if columns_added:
        print(f"✅ Migration complete! Added {len(columns_added)} new columns.")
    else:
        print("✅ Database already up to date!")
    print("=" * 70)
    print("\nYou can now run: streamlit run app.py")

if __name__ == "__main__":
    migrate_database()
