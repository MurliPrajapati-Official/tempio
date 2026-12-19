import requests
import os

# ==========================================
# SUPAJSON REST API CONFIGURATION
# ==========================================
SUPA_REST_URL = os.environ.get("SUPAJSON_REST_URL", "")
SUPA_SECRET_KEY = os.environ.get("SUPAJSON_SECRET_KEY", "")

def create_tables():
    """Ensure all required tables exist on SupaJSON using the Service Role Key."""
    print("[SupaJSON] Checking and ensuring tables exist...")
    headers = {
        "apikey": SUPA_SECRET_KEY,
        "Content-Type": "application/json"
    }
    
    # 1. Fetch list of existing tables
    try:
        res = requests.get(f"{SUPA_REST_URL}/tables", headers=headers)
        if res.status_code == 200:
            existing_tables = [t.get("name") for t in res.json() if isinstance(t, dict)]
        else:
            print(f" -> Failed to fetch tables list (Status {res.status_code}): {res.text}")
            existing_tables = []
    except Exception as e:
        print(f" -> Error checking existing tables: {e}")
        existing_tables = []

    # 2. Define schemas and create missing tables
    schemas = {
        "products": ["id", "title", "description", "category", "image", "price", "payment_url", "rating", "sales"],
        "reviews": ["id", "product_id", "name", "rating", "comment", "date"],
        "orders": ["id", "user_id", "product_id", "created_at"],
        "users": ["id", "username", "email", "password_hash", "get_notifications", "last_modified"]
    }
    
    for table_name, columns in schemas.items():
        if table_name in existing_tables:
            print(f" -> Table '{table_name}' already exists.")
            continue
            
        print(f" -> Table '{table_name}' not found. Creating...")
        create_url = f"{SUPA_REST_URL}/tables"
        payload = {
            "tableName": table_name,
            "columns": columns
        }
        try:
            res = requests.post(create_url, json=payload, headers=headers)
            if res.status_code in [200, 201]:
                print(f" -> Successfully created table: {table_name}")
            else:
                print(f" -> Failed to create table: {table_name} (Status {res.status_code}): {res.text}")
        except Exception as e:
            print(f" -> Error creating table '{table_name}': {e}")

if __name__ == "__main__":
    create_tables()
