from flask import Flask, jsonify, request, session, send_from_directory
import os
import re
import time
import datetime
from database import init_db, execute_query, hash_password, generate_uuid

# Allow `python backend/app.py` and `gunicorn backend.app:app` alike.
import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

CACHE_DATA = None
CACHE_TIMESTAMP = 0
CACHE_TTL = 300 # 5 minutes

REVIEWS_CACHE = {}
REVIEWS_TIMESTAMP = 0

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root

app = Flask(__name__, static_folder=BASE_DIR, static_url_path='')
# SECURITY: set TEMPIO_SECRET_KEY in your environment (see .env.example).
app.secret_key = os.environ.get('TEMPIO_SECRET_KEY', 'dev-insecure-change-me')

# Initialize database schemas and seed default templates
init_db()

def get_reviews():
    global REVIEWS_CACHE, REVIEWS_TIMESTAMP
    if REVIEWS_CACHE and (time.time() - REVIEWS_TIMESTAMP) < CACHE_TTL:
        return REVIEWS_CACHE
        
    try:
        rows = execute_query("SELECT product_id, name, rating, comment, date FROM reviews;")
        mapped = {}
        if rows:
            for row in rows:
                pid = str(row.get("product_id", ""))
                if pid:
                    if pid not in mapped:
                        mapped[pid] = []
                    mapped[pid].append({
                        "name": row.get("name", "Anonymous"),
                        "rating": int(row.get("rating", 5)),
                        "comment": row.get("comment", "") or row.get("review", "") or row.get("description", ""),
                        "date": row.get("date", "")
                    })
        REVIEWS_CACHE = mapped
        REVIEWS_TIMESTAMP = time.time()
        return mapped
    except Exception as e:
        print("Review Fetch Error:", e)
    return {}

def get_products(force_refresh=False):
    global CACHE_DATA, CACHE_TIMESTAMP
    
    # Memory Cache Return (Instantaneous)
    if not force_refresh and CACHE_DATA is not None and (time.time() - CACHE_TIMESTAMP) < CACHE_TTL:
        return CACHE_DATA
        
    try:
        rows = execute_query("SELECT id, title, description, category, image, price, payment_url, rating, sales FROM products;")
        products = []
        if rows:
            for row in rows:
                try:
                    price_val = row.get("price", 0)
                    price = float(price_val) if price_val != "" and price_val is not None else 0.0
                    
                    rating_val = row.get("rating", 0)
                    rating = float(rating_val) if rating_val != "" and rating_val is not None else 5.0
                    
                    sales_val = str(row.get("sales", "0")).strip()
                    sales = int(float(sales_val)) if sales_val.replace('.', '', 1).isdigit() else 0
                    
                    category = str(row.get("category", "all")).lower().strip()
                    image_url = row.get("image", "assets/prod1.png")
                    
                    products.append({
                        "id": str(row.get("id", "")),
                        "title": row.get("title", "Unnamed Product"),
                        "description": row.get("description", ""),
                        "category": category,
                        "image": image_url,
                        "price": price,
                        "payment_url": str(row.get("payment_url", "#")),
                        "rating": rating,
                        "sales": sales,
                        "reviews": 0 
                    })
                except Exception as row_e:
                    print(f"Skipping row due to error: {row_e}")
                    
            CACHE_DATA = products
            CACHE_TIMESTAMP = time.time()
            return products
    except Exception as e:
        print(f"Error fetching from SQL database: {e}")
        
    return []

@app.route('/')
def index():
    return send_from_directory(BASE_DIR, 'index.html')

# SECURITY: only safe, public assets are served. Source files (*.py),
# databases (*.db) and anything else at the repo root stay private.
ALLOWED_STATIC_DIRS = ('css', 'js', 'assets', 'data')
ALLOWED_ROOT_EXTS = ('.html', '.png', '.ico', '.svg', '.json', '.txt', '.webmanifest')

@app.route('/<path:path>')
def serve_file(path):
    first = path.split('/')[0]
    if first in ALLOWED_STATIC_DIRS or path.endswith(ALLOWED_ROOT_EXTS):
        full = os.path.join(BASE_DIR, path)
        if os.path.isfile(full):
            return send_from_directory(BASE_DIR, path)
    return "Not Found", 404

@app.route('/api/products')
def api_products():
    products = get_products()
    category = request.args.get('category')
    sort = request.args.get('sort')
    
    filtered = products
    if category and category != 'all':
        search_cat = category.lower()
        filtered = [p for p in products if p.get('category') and search_cat in p['category'].lower()]
        
    if sort == 'price-asc':
        filtered = sorted(filtered, key=lambda x: x['price'])
    elif sort == 'price-desc':
        filtered = sorted(filtered, key=lambda x: x['price'], reverse=True)
    elif sort == 'popular': 
        filtered = sorted(filtered, key=lambda x: x['sales'], reverse=True) # Sort by actual SQL sales
        
    return jsonify(filtered)

@app.route('/api/cart', methods=['GET', 'POST', 'DELETE'])
def api_cart():
    if 'cart' not in session:
        session['cart'] = []
        
    if request.method == 'GET':
        products = get_products() # Memory cached, ultra fast!
        enriched_cart = []
        clean_cart = []
        total = 0
        for item in session['cart']:
            prod = next((p for p in products if str(p['id']) == str(item['id'])), None)
            if prod:
                enriched_cart.append({"product": prod, "quantity": item['quantity']})
                clean_cart.append(item)
                total += prod['price'] * item['quantity']
                
        # Self-healing mechanism: purge orphaned cookie items deleted from Sheets
        if len(clean_cart) != len(session['cart']):
            session['cart'] = clean_cart
            session.modified = True
            
        # Emit secure counts
        return jsonify({"items": enriched_cart, "total": total, "count": len(enriched_cart)})
        
    if request.method == 'POST':
        data = request.json
        prod_id = data.get('id')
        if not prod_id: return jsonify({"error": "No ID provided"}), 400
        
        cart = session['cart']
        existing = next((i for i in cart if i['id'] == prod_id), None)
        if existing:
            existing['quantity'] += 1
        else:
            cart.append({'id': prod_id, 'quantity': 1})
        session.modified = True
        return jsonify({"success": True})
        
    if request.method == 'DELETE':
        prod_id = request.args.get('id')
        session['cart'] = [i for i in session['cart'] if str(i['id']) != str(prod_id)]
        session.modified = True
        return jsonify({"success": True})

@app.route('/api/checkout-success', methods=['POST'])
def checkout_success():
    data = request.json
    prod_id = data.get('product_id')
    user_id = data.get('user_id')
    if not prod_id: return jsonify({"error": "No product ID provided"}), 400
    
    try:
        # Track Order first (if user is logged in)
        if user_id:
            execute_query(
                "INSERT INTO orders (user_id, product_id) VALUES (%s, %s);", 
                (user_id, prod_id), 
                fetch=False, 
                commit=True
            )
            
        # Increment sales natively
        execute_query(
            "UPDATE products SET sales = sales + 1 WHERE id = %s;", 
            (prod_id,), 
            fetch=False, 
            commit=True
        )
        
        # Invalidate product cache
        global CACHE_TIMESTAMP
        CACHE_TIMESTAMP = 0
        
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/cart-checkout-success', methods=['POST'])
def cart_checkout_success():
    data = request.json
    product_ids = data.get('product_ids', [])
    if not product_ids: return jsonify({"error": "Cart is empty"}), 400
    
    try:
        products = get_products(force_refresh=True) # Force pull latest from DB
    except Exception as e:
        return jsonify({"error": "Failed to sync with database: " + str(e)}), 500
        
    unlocked_files = []
    user_id = data.get('user_id')
    
    # Iterate and increment popularity + record orders
    for pid in product_ids:
        try:
            # Record Order if user is logged in
            if user_id:
                execute_query(
                    "INSERT INTO orders (user_id, product_id) VALUES (%s, %s);", 
                    (user_id, pid), 
                    fetch=False, 
                    commit=True
                )
                
            # Increment sales count
            execute_query(
                "UPDATE products SET sales = sales + 1 WHERE id = %s;", 
                (pid,), 
                fetch=False, 
                commit=True
            )
        except Exception as e:
            print("Cart checkout record error:", e)
            
        # Securely collect the private payment_url (download link)
        match = next((p for p in products if str(p['id']) == str(pid)), None)
        if match and match.get('payment_url') and match['payment_url'] != '#':
            unlocked_files.append({
                "title": match['title'],
                "url": match['payment_url']
            })
            
    # Purge the cart completely now that checkout was successful!
    session['cart'] = []
    session.modified = True
    
    # Force cache expiry so sales trackers sync instantly on the next load
    global CACHE_TIMESTAMP
    CACHE_TIMESTAMP = 0
    
    return jsonify({"success": True, "downloads": unlocked_files})

@app.route('/api/reviews/<product_id>', methods=['GET'])
def api_get_reviews(product_id):
    all_reviews = get_reviews()
    
    # Return matched product reviews natively
    if all_reviews and str(product_id) in all_reviews:
        return jsonify(all_reviews[str(product_id)])
    return jsonify([])

@app.route('/api/submit-review', methods=['POST'])
def submit_review():
    data = request.json
    if not data or not data.get('product_id'):
        return jsonify({"error": "Invalid Data"}), 400
        
    p_id = str(data.get('product_id'))
    name = str(data.get('name', 'Anonymous'))[:50]
    rating = int(data.get('rating', 5))
    comment = str(data.get('comment', ''))[:500]
    date_str = datetime.datetime.now(datetime.timezone.utc).isoformat() + 'Z'
    
    try:
        # Insert review into database
        execute_query(
            "INSERT INTO reviews (product_id, name, rating, comment, date) VALUES (%s, %s, %s, %s, %s);",
            (p_id, name, rating, comment, date_str),
            fetch=False,
            commit=True
        )
        
        # Calculate new average rating
        avg_row = execute_query(
            "SELECT AVG(rating) as avg_rating FROM reviews WHERE product_id = %s;", 
            (p_id,), 
            one=True
        )
        if avg_row and avg_row.get("avg_rating") is not None:
            new_avg = round(float(avg_row["avg_rating"]), 1)
            execute_query(
                "UPDATE products SET rating = %s WHERE id = %s;", 
                (new_avg, p_id), 
                fetch=False, 
                commit=True
            )
            
        # Forcibly invalidate Reviews Cache safely so the new comment appears instantly!
        global REVIEWS_TIMESTAMP
        REVIEWS_TIMESTAMP = 0
        global CACHE_TIMESTAMP
        CACHE_TIMESTAMP = 0
        
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ==========================================
# AUTHENTICATION & ORDERS
# ==========================================
@app.route('/api/auth/signup', methods=['POST'])
def auth_signup():
    data = request.json
    email = str(data.get('email', '')).lower().strip()
    username = str(data.get('username', '')).strip()
    password = str(data.get('password', ''))
    
    if not email or not password or not username:
        return jsonify({"error": "Missing required fields"}), 400
        
    try:
        # Check if email is already registered
        existing = execute_query("SELECT id FROM users WHERE LOWER(email) = LOWER(%s);", (email,), one=True)
        if existing:
            return jsonify({"error": "Email securely registered already."}), 400
            
        new_user_id = generate_uuid()
        hashed_pass = hash_password(password)
        
        execute_query(
            "INSERT INTO users (id, username, email, password_hash, get_notifications, last_modified) VALUES (%s, %s, %s, %s, 'yes', '');",
            (new_user_id, username, email, hashed_pass),
            fetch=False,
            commit=True
        )
        
        return jsonify({
            "success": True, 
            "user_id": new_user_id,
            "username": username,
            "email": email,
            "get_notifications": "yes"
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def auth_login():
    data = request.json
    email = str(data.get('email', '')).lower().strip()
    password = str(data.get('password', ''))
    
    if not email or not password:
        return jsonify({"error": "Missing credentials"}), 400
        
    try:
        hashed_pass = hash_password(password)
        user = execute_query(
            "SELECT id, username, email, get_notifications FROM users WHERE LOWER(email) = LOWER(%s) AND password_hash = %s;",
            (email, hashed_pass),
            one=True
        )
        
        if user:
            return jsonify({
                "success": True,
                "user_id": user["id"],
                "username": user["username"],
                "email": user["email"],
                "get_notifications": user["get_notifications"] or "yes"
            })
            
        return jsonify({"error": "Invalid email or password"}), 401
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/auth/update', methods=['POST'])
def auth_update_profile():
    data = request.json
    user_id = data.get('user_id')
    if not user_id: return jsonify({"error": "Missing user_id"}), 400
    
    try:
        user = execute_query("SELECT password_hash, last_modified FROM users WHERE id = %s;", (user_id,), one=True)
        if not user:
            return jsonify({"error": "User not found"}), 404
            
        last_modified_str = user.get("last_modified")
        if last_modified_str:
            try:
                # Standard Python timezone aware comparison
                last_date = datetime.datetime.fromisoformat(last_modified_str.replace('Z', '+00:00'))
                if last_date.tzinfo is None:
                    last_date = last_date.replace(tzinfo=datetime.timezone.utc)
                now = datetime.datetime.now(datetime.timezone.utc)
                diff = now - last_date
                if diff.days <= 30:
                    return jsonify({"error": "You can only change your profile details once every 30 days."}), 400
            except Exception as parse_err:
                print("Profile update cooldown parse error:", parse_err)
                
        email = str(data.get('email', '')).lower().strip()
        username = str(data.get('username', '')).strip()
        password = str(data.get('password', ''))
        
        if not email or not username:
            return jsonify({"error": "Missing required fields"}), 400
            
        curr_hashed = user.get("password_hash")
        hashed_pass = hash_password(password) if password else curr_hashed
        now_str = datetime.datetime.now(datetime.timezone.utc).isoformat() + 'Z'
        
        execute_query(
            "UPDATE users SET username = %s, email = %s, password_hash = %s, last_modified = %s WHERE id = %s;",
            (username, email, hashed_pass, now_str, user_id),
            fetch=False,
            commit=True
        )
        
        return jsonify({
            "success": True, 
            "username": username,
            "email": email
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/auth/delete', methods=['POST'])
def auth_delete_account():
    data = request.json
    user_id = data.get('user_id')
    if not user_id: return jsonify({"error": "Missing user_id"}), 400
    
    try:
        # Cascade delete takes care of corresponding orders dynamically!
        execute_query("DELETE FROM users WHERE id = %s;", (user_id,), fetch=False, commit=True)
        execute_query("DELETE FROM reviews WHERE name = %s;", (user_id,), fetch=False, commit=True)
        
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/user/notifications', methods=['POST'])
def update_notifications():
    data = request.json
    user_id = data.get('user_id')
    notify = "yes" if data.get('notify') else ""
    if not user_id: return jsonify({"error": "Missing user_id"}), 400
    
    try:
        execute_query(
            "UPDATE users SET get_notifications = %s WHERE id = %s;", 
            (notify, user_id), 
            fetch=False, 
            commit=True
        )
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/orders/<user_id>', methods=['GET'])
def get_user_orders(user_id):
    try:
        rows = execute_query("SELECT product_id FROM orders WHERE user_id = %s;", (user_id,))
        pids = []
        if rows:
            pids = [str(r.get("product_id")) for r in rows]
        return jsonify(pids)
    except Exception as e:
        print("Order Fetch Error:", e)
        return jsonify([])

if __name__ == '__main__':
    app.run(debug=os.environ.get('FLASK_DEBUG') == '1', port=int(os.environ.get('PORT', 5000)))
