import re

with open('app.py', 'r', encoding='utf-8') as f:
    code = f.read()

# 1. Update checkout_success
val1 = """@app.route('/api/checkout-success', methods=['POST'])
def checkout_success():
    data = request.json
    prod_id = data.get('product_id')
    if not prod_id: return jsonify({"error": "No ID provided"}), 400
    
    try:
        # Ping the Apps Script deployed URL to increment sales on the Google Sheet natively
        requests.post(GOOGLE_APPS_SCRIPT_URL, json={"product_id": prod_id}, timeout=10)
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500"""

new_val1 = """@app.route('/api/checkout-success', methods=['POST'])
def checkout_success():
    data = request.json
    prod_id = data.get('product_id')
    user_id = data.get('user_id')
    if not prod_id: return jsonify({"error": "No product ID provided"}), 400
    
    try:
        # Track Order first (if user is logged in)
        if user_id:
            requests.post(GOOGLE_APPS_SCRIPT_URL, json={"action": "add_order", "user_id": user_id, "product_ids": [prod_id]}, timeout=10)
            
        # Increment sales natively
        requests.post(GOOGLE_APPS_SCRIPT_URL, json={"product_id": prod_id}, timeout=10)
        
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500"""

# 2. Update cart_checkout_success
val2 = """    # Iterate and increment popularity
    for pid in product_ids:
        try:
            # Tell Google Sheets to increment Popular tracker sequentially (+1)
            requests.post(GOOGLE_APPS_SCRIPT_URL, json={"product_id": pid}, timeout=5)
        except Exception:
            pass # Fail silently on trackers to guarantee the user gets their files no matter what"""
            
new_val2 = """    # Record Orders to Database
    user_id = data.get('user_id')
    if user_id:
        try:
            requests.post(GOOGLE_APPS_SCRIPT_URL, json={"action": "add_order", "user_id": user_id, "product_ids": product_ids}, timeout=10)
        except Exception: pass
        
    # Iterate and increment popularity
    for pid in product_ids:
        try:
            # Tell Google Sheets to increment Popular tracker sequentially (+1)
            requests.post(GOOGLE_APPS_SCRIPT_URL, json={"product_id": pid}, timeout=5)
        except Exception:
            pass # Fail silently on trackers to guarantee the user gets their files no matter what"""

# 3. Add auth routes
new_routes = """

# ==========================================
# AUTHENTICATION & ORDERS
# ==========================================
@app.route('/api/auth/signup', methods=['POST'])
def auth_signup():
    data = request.json
    data['action'] = 'auth_signup'
    try:
        resp = requests.post(GOOGLE_APPS_SCRIPT_URL, json=data, timeout=15)
        if resp.status_code == 200:
            gs_resp = resp.json()
            if gs_resp.get("error"):
                return jsonify({"error": gs_resp.get("error")}), 400
            return jsonify(gs_resp)
        return jsonify({"error": "Backend Error"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def auth_login():
    data = request.json
    data['action'] = 'auth_login'
    try:
        resp = requests.post(GOOGLE_APPS_SCRIPT_URL, json=data, timeout=15)
        if resp.status_code == 200:
            gs_resp = resp.json()
            if gs_resp.get("error"):
                return jsonify({"error": gs_resp.get("error")}), 401
            return jsonify(gs_resp)
        return jsonify({"error": "Backend Error"}), 500
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/orders/<user_id>', methods=['GET'])
def get_user_orders(user_id):
    try:
        resp = requests.get(GOOGLE_APPS_SCRIPT_URL + f"?action=get_orders&user_id={user_id}", timeout=15)
        if resp.status_code == 200:
            return jsonify(resp.json())
        return jsonify([])
    except Exception as e:
        print("Order Fetch Error:", e)
        return jsonify([])

"""

code = code.replace(val1, new_val1)
code = code.replace(val2, new_val2)
if "def auth_signup()" not in code:
    code = code.replace("if __name__ == '__main__':", new_routes + "if __name__ == '__main__':")

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(code)
print("app.py updated successfully")
