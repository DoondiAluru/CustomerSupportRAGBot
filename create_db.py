import sqlite3

# Connect to SQLite database (creates users.db if it doesn't exist)
conn = sqlite3.connect("users.db")

# Create cursor
cursor = conn.cursor()

# Create users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    membership_tier TEXT NOT NULL
)
""")

# Remove existing data (optional)
cursor.execute("DELETE FROM users")

# Sample users
users = [
    (101, "Riya Sharma", "Gold"),
    (102, "Aman Verma", "Silver"),
    (103, "Neha Iyer", "Platinum")
]

# Insert sample users
cursor.executemany(
    "INSERT INTO users (user_id, name, membership_tier) VALUES (?, ?, ?)",
    users
)

# Save changes
conn.commit()

# Close database
conn.close()

print("Database created successfully!")
print("Users inserted successfully!")