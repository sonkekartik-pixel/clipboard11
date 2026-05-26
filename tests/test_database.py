import pytest
import os
import tempfile
from clipboard_manager.database import Database

@pytest.fixture
def temp_db():
    fd, path = tempfile.mkstemp(suffix='.db')
    os.close(fd)
    db = Database(path)
    yield db
    db.conn.close()
    os.unlink(path)

def test_init_creates_tables(temp_db):
    """Database initializes and creates tables"""
    cursor = temp_db.conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = [row[0] for row in cursor.fetchall()]
    assert 'entries' in tables

def test_insert_entry(temp_db):
    """Can insert a new text entry"""
    entry_id = temp_db.insert_entry("hello world")
    assert entry_id is not None
    row = temp_db.conn.execute("SELECT text FROM entries WHERE id = ?", (entry_id,)).fetchone()
    assert row[0] == "hello world"

def test_insert_duplicate_bumps_timestamp(temp_db):
    """Inserting same text twice updates timestamp instead of creating duplicate"""
    id1 = temp_db.insert_entry("hello")
    import time; time.sleep(0.01)
    id2 = temp_db.insert_entry("hello")
    assert id1 == id2  # Same entry
    cursor = temp_db.conn.execute("SELECT COUNT(*) FROM entries")
    assert cursor.fetchone()[0] == 1  # Only one row

def test_get_all_entries(temp_db):
    """Returns all entries ordered by last_used_at desc"""
    temp_db.insert_entry("first")
    temp_db.insert_entry("second")
    temp_db.insert_entry("third")
    entries = temp_db.get_all_entries()
    texts = [e['text'] for e in entries]
    assert texts == ["third", "second", "first"]

def test_search_entries(temp_db):
    """Search filters by substring match"""
    temp_db.insert_entry("apple banana")
    temp_db.insert_entry("banana cherry")
    temp_db.insert_entry("cherry date")
    results = temp_db.search_entries("banana")
    assert len(results) == 2

def test_toggle_favorite(temp_db):
    """Can mark and unmark entries as favorites"""
    entry_id = temp_db.insert_entry("test")
    temp_db.toggle_favorite(entry_id)
    entry = temp_db.get_entry(entry_id)
    assert entry['is_favorite'] == True
    temp_db.toggle_favorite(entry_id)
    entry = temp_db.get_entry(entry_id)
    assert entry['is_favorite'] == False

def test_delete_old_entries(temp_db):
    """Deletes entries older than N days, except favorites"""
    # Insert two entries and manually age the first one
    old_id = temp_db.insert_entry("old non-favorite")
    old_date = "2020-01-01 00:00:00"
    temp_db.conn.execute(
        "UPDATE entries SET copied_at = ? WHERE id = ?",
        (old_date, old_id)
    )
    temp_db.conn.commit()

    # Insert a newer entry that won't be deleted
    temp_db.insert_entry("recent entry")

    temp_db.cleanup_old_entries(30)
    entries = temp_db.get_all_entries()
    texts = [e['text'] for e in entries]

    # Old non-favorite should be deleted
    assert "old non-favorite" not in texts
    # Recent entries should remain
    assert "recent entry" in texts

def test_delete_old_entries_preserves_favorites(temp_db):
    """Favorites are never auto-deleted even when old"""
    # Insert an entry and manually age it
    old_fav_id = temp_db.insert_entry("old favorite")
    old_date = "2020-01-01 00:00:00"
    temp_db.conn.execute(
        "UPDATE entries SET copied_at = ? WHERE id = ?",
        (old_date, old_fav_id)
    )
    temp_db.conn.commit()
    # Make it a favorite
    temp_db.toggle_favorite(old_fav_id)

    temp_db.cleanup_old_entries(30)
    entries = temp_db.get_all_entries()
    texts = [e['text'] for e in entries]

    # Old favorite should be preserved
    assert "old favorite" in texts

def test_insert_entry_with_source(temp_db):
    """Can insert and retrieve entry with custom source information"""
    entry_id = temp_db.insert_entry("hello source", source_app="VS Code", source_title="main.py - VS Code")
    assert entry_id is not None
    
    entry = temp_db.get_entry(entry_id)
    assert entry['source_app'] == "VS Code"
    assert entry['source_title'] == "main.py - VS Code"
    
    # Check that search also retains it
    results = temp_db.search_entries("hello source")
    assert len(results) == 1
    assert results[0]['source_app'] == "VS Code"
    assert results[0]['source_title'] == "main.py - VS Code"