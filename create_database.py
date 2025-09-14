#!/usr/bin/env python3
"""
Create SQLite database structure for Arabizi transliterator
Simplified schema focusing on word_mappings and char_mappings tables
"""

import sqlite3
import json
import os

def create_database_structure(db_path="arabizi_transliterator.db"):
    """Create the SQLite database with the specified structure."""
    
    # Remove existing database if it exists
    if os.path.exists(db_path):
        os.remove(db_path)
        print(f"🗑️  Removed existing database: {db_path}")
    
    # Create connection and cursor
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("🚀 Creating SQLite database structure...")
    
    # Create word_mappings table
    cursor.execute("""
        CREATE TABLE word_mappings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            arabizi TEXT NOT NULL UNIQUE,
            arabic TEXT NOT NULL,  -- JSON array of Arabic options
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    print("✅ Created word_mappings table")
    
    # Create char_mappings table
    cursor.execute("""
        CREATE TABLE char_mappings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            arabizi TEXT NOT NULL,
            arabic TEXT NOT NULL,  -- JSON array of Arabic options
            position TEXT NOT NULL DEFAULT 'any' CHECK (position IN ('any', 'beginning', 'middle', 'end')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    
    print("✅ Created char_mappings table")
    
    # Create indexes for performance
    cursor.execute("CREATE INDEX idx_word_mappings_arabizi ON word_mappings(arabizi)")
    cursor.execute("CREATE INDEX idx_char_mappings_arabizi ON char_mappings(arabizi)")
    cursor.execute("CREATE INDEX idx_char_mappings_position ON char_mappings(position)")
    cursor.execute("CREATE INDEX idx_char_mappings_arabizi_position ON char_mappings(arabizi, position)")
    
    print("✅ Created performance indexes")
    
    # Commit changes and close
    conn.commit()
    conn.close()
    
    print(f"\n🎉 Database created successfully: {db_path}")
    print(f"📊 Tables created:")
    print(f"   • word_mappings (arabizi → arabic list)")
    print(f"   • char_mappings (arabizi → arabic list + position)")
    
    return db_path

def verify_database_structure(db_path="arabizi_transliterator.db"):
    """Verify the database structure was created correctly."""
    
    if not os.path.exists(db_path):
        print(f"❌ Database not found: {db_path}")
        return False
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print(f"\n🔍 Verifying database structure...")
    
    # Check tables exist
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    
    expected_tables = ['word_mappings', 'char_mappings']
    for table in expected_tables:
        if table in tables:
            print(f"✅ Table '{table}' exists")
        else:
            print(f"❌ Table '{table}' missing")
            return False
    
    # Check word_mappings structure
    cursor.execute("PRAGMA table_info(word_mappings)")
    word_columns = {row[1]: row[2] for row in cursor.fetchall()}
    print(f"\n📋 word_mappings columns:")
    for col, type_ in word_columns.items():
        print(f"   • {col}: {type_}")
    
    # Check char_mappings structure  
    cursor.execute("PRAGMA table_info(char_mappings)")
    char_columns = {row[1]: row[2] for row in cursor.fetchall()}
    print(f"\n📋 char_mappings columns:")
    for col, type_ in char_columns.items():
        print(f"   • {col}: {type_}")
    
    # Check indexes
    cursor.execute("SELECT name FROM sqlite_master WHERE type='index' AND tbl_name IN ('word_mappings', 'char_mappings')")
    indexes = [row[0] for row in cursor.fetchall()]
    print(f"\n🔧 Indexes created:")
    for index in indexes:
        if not index.startswith('sqlite_'):  # Skip auto-created indexes
            print(f"   • {index}")
    
    conn.close()
    
    print(f"\n✅ Database structure verification complete!")
    return True

def show_database_info(db_path="arabizi_transliterator.db"):
    """Show database information and sample queries."""
    
    print(f"\n📚 Database Usage Examples:")
    print(f"Database file: {db_path}")
    
    print(f"\n🔍 Sample queries to use:")
    print(f"""
# Connect to database
import sqlite3
conn = sqlite3.connect('{db_path}')
cursor = conn.cursor()

# Insert word mapping
cursor.execute('''
    INSERT INTO word_mappings (arabizi, arabic) 
    VALUES (?, ?)
''', ('marhaba', '["مرحبا"]'))

# Insert character mapping
cursor.execute('''
    INSERT INTO char_mappings (arabizi, arabic, position) 
    VALUES (?, ?, ?)
''', ('kh', '["خ"]', 'any'))

# Query word mappings
cursor.execute('SELECT * FROM word_mappings WHERE arabizi = ?', ('marhaba',))
result = cursor.fetchone()

# Query character mappings by position
cursor.execute('''
    SELECT * FROM char_mappings 
    WHERE arabizi = ? AND position IN (?, ?)
''', ('a', 'end', 'any'))
results = cursor.fetchall()

conn.commit()
conn.close()
    """)

if __name__ == "__main__":
    # Create the database structure
    db_path = create_database_structure()
    
    # Verify it was created correctly
    verify_database_structure(db_path)
    
    # Show usage information
    show_database_info(db_path)

