import os
import requests
import hashlib
import uuid
import re
import datetime

# ==========================================
# SUPAJSON REST API CONFIGURATION
# ==========================================
# SECURITY: all credentials come from environment variables, never from code.
# Copy .env.example to .env and fill in your own keys.
SUPA_REST_URL = os.environ.get('SUPAJSON_URL', '')
SUPA_API_KEY = os.environ.get('SUPAJSON_API_KEY', '')
SUPA_SECRET_KEY = os.environ.get('SUPAJSON_SECRET_KEY', '')

def _require_config():
    if not SUPA_REST_URL or not SUPA_API_KEY or not SUPA_SECRET_KEY:
        raise RuntimeError(
            "SupaJSON is not configured. Set SUPAJSON_URL, SUPAJSON_API_KEY and "
            "SUPAJSON_SECRET_KEY in your environment (see .env.example)."
        )

def get_headers():
    return {
        "apikey": SUPA_API_KEY,
        "Content-Type": "application/json"
    }

# ==========================================
# SECURE CRYPTOGRAPHY & HELPER UTILITIES
# ==========================================
def hash_password(password):
    """Secure SHA-256 password hashing matching Apps Script implementation."""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

def generate_uuid():
    """Secure random user ID generator."""
    return 'usr_' + uuid.uuid4().hex[:16]

# ==========================================
# DEFAULT SEED PRODUCTS
# ==========================================
DEFAULT_PRODUCTS = [
    {
        "id": "temp_portfolio_001",
        "title": "Modern Minimalist Portfolio",
        "description": "A clean, modern, and beautiful minimalist portfolio template designed for designers, photographers, and creatives. Built with ultra-responsive HTML and CSS with dark mode support.",
        "category": "portfolio",
        "image": "assets/prod1.png",
        "price": 19.99,
        "payment_url": "https://www.paypal.com/cgi-bin/webscr?cmd=_s-xclick&hosted_button_id=SAMPLE1",
        "rating": 4.80,
        "sales": 142
    },
    {
        "id": "temp_saas_002",
        "title": "SaaS Launchpad Template",
        "description": "High-converting landing page template designed specifically for modern SaaS products, digital startups, and marketing agencies. Includes testimonial sections, pricing tables, and beautiful smooth scroll animations.",
        "category": "landing page",
        "image": "assets/prod2.png",
        "price": 29.99,
        "payment_url": "https://www.paypal.com/cgi-bin/webscr?cmd=_s-xclick&hosted_button_id=SAMPLE2",
        "rating": 4.90,
        "sales": 289
    },
    {
        "id": "temp_ecommerce_003",
        "title": "Premium E-Commerce Platform",
        "description": "A fully featured premium e-commerce HTML/CSS template featuring a clean product grid, shopping cart interface, verified review sections, and integrated payment gateway structures.",
        "category": "e-commerce",
        "image": "assets/prod3.png",
        "price": 49.00,
        "payment_url": "https://www.paypal.com/cgi-bin/webscr?cmd=_s-xclick&hosted_button_id=SAMPLE3",
        "rating": 4.70,
        "sales": 94
    },
    {
        "id": "temp_studio_004",
        "title": "Creative Studio Showcase",
        "description": "Immersive grid-based portfolio theme for creative studios, developers, and visual artists. Featuring modern typography, custom slider animations, and lightweight glassmorphic layouts.",
        "category": "portfolio",
        "image": "assets/prod4.png",
        "price": 24.99,
        "payment_url": "https://www.paypal.com/cgi-bin/webscr?cmd=_s-xclick&hosted_button_id=SAMPLE4",
        "rating": 4.60,
        "sales": 112
    }
]

# ==========================================
# DATABASE INITIALIZATION AND SEEDING
# ==========================================
def create_tables():
    """Ensure all required tables exist on SupaJSON using the Service Role Key."""
    _require_config()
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


def init_db():
    _require_config()
    print("[SupaJSON] Initializing database connection...")
    try:
        # 1. Ensure tables exist
        create_tables()
        
        # 2. Check if products exist in SupaJSON and seed if empty
        res = requests.get(f"{SUPA_REST_URL}/tables/products/rows", headers=get_headers())
        if res.status_code == 200:
            products = res.json()
            if not products:
                print("[SupaJSON] Products table is empty. Seeding premium templates...")
                for p in DEFAULT_PRODUCTS:
                    seed_res = requests.post(f"{SUPA_REST_URL}/tables/products/rows", json=p, headers=get_headers())
                    if seed_res.status_code in [200, 201]:
                        print(f" -> Successfully seeded product: {p['title']}")
                    else:
                        print(f" -> Failed to seed product {p['title']}: {seed_res.text}")
            else:
                print(f"[SupaJSON] Found {len(products)} products in database. Seeding skipped.")
        else:
            print(f"[SupaJSON] Error fetching products status ({res.status_code}): {res.text}")
    except Exception as e:
        print("[SupaJSON] DB Initialization error:", e)

# ==========================================
# TRANSPARENT SQL-TO-REST TRANSLATION LAYER
# ==========================================
def execute_query(query, params=(), fetch=True, commit=False, one=False):
    _require_config()
    normalized_query = re.sub(r'\s+', ' ', query.strip().replace('\n', ' '))
    print(f"\n[SupaJSON] Translating query: {normalized_query}")
    print(f"[SupaJSON] Parameters: {params}")

    try:
        # 1. SELECT ALL REVIEWS
        # SELECT product_id, name, rating, comment, date FROM reviews;
        if "FROM reviews" in normalized_query and "WHERE" not in normalized_query:
            res = requests.get(f"{SUPA_REST_URL}/tables/reviews/rows", headers=get_headers())
            rows = res.json() if res.status_code == 200 else []
            return rows

        # 2. SELECT ALL PRODUCTS
        # SELECT id, title, description, category, image, price, payment_url, rating, sales FROM products;
        if "FROM products" in normalized_query and "WHERE" not in normalized_query:
            res = requests.get(f"{SUPA_REST_URL}/tables/products/rows", headers=get_headers())
            rows = res.json() if res.status_code == 200 else []
            return rows

        # 3. INSERT INTO ORDERS
        # INSERT INTO orders (user_id, product_id) VALUES (%s, %s);
        if "INSERT INTO orders" in normalized_query:
            order_data = {
                "user_id": params[0],
                "product_id": params[1],
                "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat() + 'Z'
            }
            res = requests.post(f"{SUPA_REST_URL}/tables/orders/rows", json=order_data, headers=get_headers())
            return None

        # 4. UPDATE PRODUCT SALES
        # UPDATE products SET sales = sales + 1 WHERE id = %s;
        if "UPDATE products SET sales = sales + 1" in normalized_query:
            prod_id = params[0]
            # Fetch products to find the matching one
            res_get = requests.get(f"{SUPA_REST_URL}/tables/products/rows", headers=get_headers())
            if res_get.status_code == 200:
                products = res_get.json()
                product = next((p for p in products if p.get('id') == prod_id), None)
                if product:
                    product['sales'] = int(product.get('sales', 0)) + 1
                    # PUT the full updated object back to SupaJSON
                    res_put = requests.put(f"{SUPA_REST_URL}/tables/products/rows/{prod_id}", json=product, headers=get_headers())
                    print(f" -> Product {prod_id} sales updated: {product['sales']}")
            return None

        # 5. SELECT AVG REVIEW RATING FOR A PRODUCT
        # SELECT AVG(rating) as avg_rating FROM reviews WHERE product_id = %s;
        if "AVG(rating)" in normalized_query and "product_id =" in normalized_query:
            prod_id = params[0]
            res = requests.get(f"{SUPA_REST_URL}/tables/reviews/rows", headers=get_headers())
            if res.status_code == 200:
                reviews = res.json()
                filtered = [r for r in reviews if r.get('product_id') == prod_id]
                ratings = [float(r['rating']) for r in filtered if r.get('rating') is not None]
                avg_val = sum(ratings) / len(ratings) if ratings else 0.0
                return {"avg_rating": avg_val} if one else [{"avg_rating": avg_val}]
            return {"avg_rating": 0.0} if one else [{"avg_rating": 0.0}]

        # 6. UPDATE PRODUCT RATING
        # UPDATE products SET rating = %s WHERE id = %s;
        if "UPDATE products SET rating =" in normalized_query:
            new_rating = float(params[0])
            prod_id = params[1]
            # Fetch products to find the matching one
            res_get = requests.get(f"{SUPA_REST_URL}/tables/products/rows", headers=get_headers())
            if res_get.status_code == 200:
                products = res_get.json()
                product = next((p for p in products if p.get('id') == prod_id), None)
                if product:
                    product['rating'] = new_rating
                    requests.put(f"{SUPA_REST_URL}/tables/products/rows/{prod_id}", json=product, headers=get_headers())
                    print(f" -> Product {prod_id} rating updated: {new_rating}")
            return None

        # 7. SELECT USER ID BY LOWER EMAIL (DUPLICATE CHECK)
        # SELECT id FROM users WHERE LOWER(email) = LOWER(%s);
        if "SELECT id FROM users" in normalized_query and "LOWER(email)" in normalized_query:
            target_email = params[0].lower().strip()
            res = requests.get(f"{SUPA_REST_URL}/tables/users/rows", headers=get_headers())
            if res.status_code == 200:
                users = res.json()
                user = next((u for u in users if u.get('email', '').lower().strip() == target_email), None)
                if user:
                    return {"id": user['id']} if one else [{"id": user['id']}]
            return None if one else []

        # 8. INSERT INTO USERS (SIGNUP)
        # INSERT INTO users (id, username, email, password_hash, get_notifications, last_modified) VALUES (%s, %s, %s, %s, 'yes', '');
        if "INSERT INTO users" in normalized_query:
            user_data = {
                "id": params[0],
                "username": params[1],
                "email": params[2],
                "password_hash": params[3],
                "get_notifications": "yes",
                "last_modified": ""
            }
            res = requests.post(f"{SUPA_REST_URL}/tables/users/rows", json=user_data, headers=get_headers())
            return None

        # 9. SELECT USER FOR LOGIN
        # SELECT id, username, email, get_notifications FROM users WHERE LOWER(email) = LOWER(%s) AND password_hash = %s;
        if "SELECT id, username, email, get_notifications FROM users" in normalized_query:
            target_email = params[0].lower().strip()
            password_hash = params[1]
            res = requests.get(f"{SUPA_REST_URL}/tables/users/rows", headers=get_headers())
            if res.status_code == 200:
                users = res.json()
                user = next((u for u in users if u.get('email', '').lower().strip() == target_email and u.get('password_hash') == password_hash), None)
                if user:
                    res_dict = {
                        "id": user['id'],
                        "username": user['username'],
                        "email": user['email'],
                        "get_notifications": user.get('get_notifications', 'yes')
                    }
                    return res_dict if one else [res_dict]
            return None if one else []

        # 10. SELECT PASSWORD AND COOLDOWN FOR USER UPDATE
        # SELECT password_hash, last_modified FROM users WHERE id = %s;
        if "SELECT password_hash, last_modified FROM users" in normalized_query:
            user_id = params[0]
            res = requests.get(f"{SUPA_REST_URL}/tables/users/rows", headers=get_headers())
            if res.status_code == 200:
                users = res.json()
                user = next((u for u in users if u.get('id') == user_id), None)
                if user:
                    res_dict = {
                        "password_hash": user['password_hash'],
                        "last_modified": user.get('last_modified', '')
                    }
                    return res_dict if one else [res_dict]
            return None if one else []

        # 11. UPDATE USER PROFILE DETAILS
        # UPDATE users SET username = %s, email = %s, password_hash = %s, last_modified = %s WHERE id = %s;
        if "UPDATE users SET username = %s" in normalized_query:
            username = params[0]
            email = params[1]
            password_hash = params[2]
            last_modified = params[3]
            user_id = params[4]
            # Fetch user to preserve other potential fields
            res_get = requests.get(f"{SUPA_REST_URL}/tables/users/rows", headers=get_headers())
            if res_get.status_code == 200:
                users = res_get.json()
                user = next((u for u in users if u.get('id') == user_id), None)
                if user:
                    user['username'] = username
                    user['email'] = email
                    user['password_hash'] = password_hash
                    user['last_modified'] = last_modified
                    requests.put(f"{SUPA_REST_URL}/tables/users/rows/{user_id}", json=user, headers=get_headers())
                    print(f" -> User profile {user_id} updated.")
            return None

        # 12. DELETE USER ACCOUNT
        # DELETE FROM users WHERE id = %s;
        if "DELETE FROM users WHERE id =" in normalized_query:
            user_id = params[0]
            res = requests.delete(f"{SUPA_REST_URL}/tables/users/rows/{user_id}", headers=get_headers())
            print(f" -> User {user_id} deleted from database.")
            return None

        # 13. DELETE USER REVIEWS
        # DELETE FROM reviews WHERE name = %s;
        if "DELETE FROM reviews WHERE name =" in normalized_query:
            name_val = params[0]
            # Fetch reviews to delete them one by one
            res_get = requests.get(f"{SUPA_REST_URL}/tables/reviews/rows", headers=get_headers())
            if res_get.status_code == 200:
                reviews = res_get.json()
                to_delete = [r for r in reviews if r.get('name') == name_val]
                for r in to_delete:
                    requests.delete(f"{SUPA_REST_URL}/tables/reviews/rows/{r['id']}", headers=get_headers())
                print(f" -> Deleted {len(to_delete)} reviews left by user {name_val}.")
            return None

        # 14. UPDATE USER NOTIFICATIONS PREFERENCE
        # UPDATE users SET get_notifications = %s WHERE id = %s;
        if "UPDATE users SET get_notifications =" in normalized_query:
            notify_pref = params[0]
            user_id = params[1]
            res_get = requests.get(f"{SUPA_REST_URL}/tables/users/rows", headers=get_headers())
            if res_get.status_code == 200:
                users = res_get.json()
                user = next((u for u in users if u.get('id') == user_id), None)
                if user:
                    user['get_notifications'] = notify_pref
                    requests.put(f"{SUPA_REST_URL}/tables/users/rows/{user_id}", json=user, headers=get_headers())
                    print(f" -> User {user_id} notifications set to: {notify_pref}")
            return None

        # 15. SELECT ORDERED PRODUCT IDS FOR A USER
        # SELECT product_id FROM orders WHERE user_id = %s;
        if "SELECT product_id FROM orders WHERE user_id =" in normalized_query:
            user_id = params[0]
            res = requests.get(f"{SUPA_REST_URL}/tables/orders/rows", headers=get_headers())
            if res.status_code == 200:
                orders = res.json()
                filtered = [o for o in orders if o.get('user_id') == user_id]
                res_rows = [{"product_id": o['product_id']} for o in filtered]
                return res_rows
            return []

        # 16. INSERT INTO REVIEWS
        # INSERT INTO reviews (product_id, name, rating, comment, date) VALUES (%s, %s, %s, %s, %s);
        if "INSERT INTO reviews" in normalized_query:
            review_data = {
                "product_id": params[0],
                "name": params[1],
                "rating": int(params[2]),
                "comment": params[3],
                "date": params[4]
            }
            res = requests.post(f"{SUPA_REST_URL}/tables/reviews/rows", json=review_data, headers=get_headers())
            return None

        print(f"[SupaJSON] Warning: Query did not match any custom translation patterns: {normalized_query}")
        return None

    except Exception as e:
        print(f"[SupaJSON] Translation execution error: {e}")
        return None if one else []
