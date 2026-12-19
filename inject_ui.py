import os

css_append = """

/* ============================================================
   USER AUTH & DROPDOWN UI
   ============================================================ */
.user-auth-wrapper {
    position: relative;
    margin-left: 10px;
}

.auth-toggle-btn {
    padding: 8px 16px !important;
    font-weight: 600;
}

.user-profile-menu {
    position: relative;
}

.user-avatar-btn {
    width: 44px;
    height: 44px;
    border-radius: 50%;
    background: var(--clr-mid);
    border: 2px solid var(--clr-dark);
    display: flex;
    align-items: center;
    justify-content: center;
    cursor: pointer;
    transition: transform var(--t-fast);
}

.user-avatar-btn:hover {
    transform: scale(1.05);
}

.avatar-initial {
    font-family: var(--font-heading);
    font-weight: 700;
    font-size: 20px;
    color: var(--clr-dark);
    text-transform: uppercase;
}

.user-dropdown {
    position: absolute;
    top: calc(100% + 10px);
    right: 0;
    width: 240px;
    background: var(--color-surface);
    border-radius: var(--radius-sm);
    box-shadow: var(--shadow-card);
    border: 1px solid var(--color-border);
    opacity: 0;
    visibility: hidden;
    transform: translateY(10px);
    transition: opacity var(--t-fast), transform var(--t-fast), visibility var(--t-fast);
    z-index: 210;
}

.user-dropdown.open {
    opacity: 1;
    visibility: visible;
    transform: translateY(0);
}

.dropdown-header {
    padding: var(--space-2) var(--space-3);
    border-bottom: 1px solid var(--color-border);
}

.dd-name { font-weight: 700; color: var(--clr-dark); margin:0; }
.dd-email { font-size: 13px; color: var(--text-muted); margin:0; word-break: break-all; }

.dropdown-links {
    list-style: none;
    padding: var(--space-1) 0;
    margin: 0;
}

.dropdown-links li a {
    display: block;
    padding: 8px var(--space-3);
    text-decoration: none;
    color: var(--clr-dark);
    font-weight: 500;
    transition: background var(--t-fast);
}

.dropdown-links li a:hover {
    background: rgba(174,183,132,0.15);
}

.dropdown-links hr {
    border: none;
    border-top: 1px solid var(--color-border);
    margin: var(--space-1) 0;
}

/* ============================================================
   AUTH MODAL UI
   ============================================================ */
.auth-overlay {
    position: fixed;
    inset: 0;
    background: rgba(65, 67, 27, 0.6);
    backdrop-filter: blur(8px);
    -webkit-backdrop-filter: blur(8px);
    z-index: 1000;
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    visibility: hidden;
    transition: opacity var(--t-smooth), visibility var(--t-smooth);
}

.auth-overlay.open {
    opacity: 1;
    visibility: visible;
}

.auth-modal {
    background: var(--color-surface);
    width: 100%;
    max-width: 420px;
    border-radius: var(--radius-card);
    padding: var(--space-4);
    box-shadow: var(--shadow-hover);
    position: relative;
    transform: translateY(20px);
    transition: transform var(--t-smooth);
}

.auth-overlay.open .auth-modal {
    transform: translateY(0);
}

.auth-close {
    position: absolute;
    top: 16px;
    right: 20px;
    background: transparent;
    border: none;
    font-size: 28px;
    cursor: pointer;
    color: var(--text-muted);
}

.auth-tabs {
    display: flex;
    border-bottom: 2px solid var(--color-border);
    margin-bottom: var(--space-4);
}

.auth-tab {
    flex: 1;
    background: transparent;
    border: none;
    padding: var(--space-2);
    font-family: var(--font-heading);
    font-size: 18px;
    font-weight: 600;
    color: var(--text-muted);
    cursor: pointer;
    border-bottom: 3px solid transparent;
    margin-bottom: -2px;
}

.auth-tab.active {
    color: var(--clr-dark);
    border-bottom-color: var(--clr-dark);
}

.auth-form {
    display: none;
}

.auth-form.active {
    display: block;
    animation: fadeIn 0.3s ease;
}

.input-group {
    margin-bottom: var(--space-3);
}

.input-group label {
    display: block;
    font-size: 14px;
    font-weight: 600;
    margin-bottom: 6px;
    color: var(--clr-dark);
}

.input-group input {
    width: 100%;
    padding: 12px 16px;
    border: 1px solid var(--color-border-strong);
    border-radius: var(--radius-sm);
    font-family: var(--font-body);
    font-size: 16px;
    background: #fff;
    outline: none;
}

.input-group input:focus {
    border-color: var(--clr-mid);
    box-shadow: 0 0 0 3px rgba(174,183,132,0.2);
}

.auth-error {
    color: #d9534f;
    font-size: 14px;
    margin: 0 0 16px 0;
    min-height: 20px;
}
"""

with open('css/style.css', 'a', encoding='utf-8') as f:
    f.write(css_append)


files = ['index.html', 'shop.html', 'product.html', 'about.html']

nav_html = """
        <!-- USER AUTH / PROFILE -->
        <div class="user-auth-wrapper" id="nav-user-container">
            <button class="btn btn-secondary auth-toggle-btn" id="nav-login-btn">Log In</button>
            <div class="user-profile-menu" id="nav-profile-menu" style="display: none;">
                <button class="user-avatar-btn" id="user-avatar-btn">
                    <span class="avatar-initial" id="user-avatar-text">U</span>
                </button>
                <div class="user-dropdown" id="user-dropdown">
                    <div class="dropdown-header">
                        <p class="dd-name" id="dd-username">Username</p>
                        <p class="dd-email" id="dd-email">user@email.com</p>
                    </div>
                    <ul class="dropdown-links">
                        <li><a href="profile.html">Profile Info</a></li>
                        <li><a href="orders.html">Your Orders</a></li>
                        <li><a href="#" style="opacity: 0.5; pointer-events: none;">Settings</a></li>
                        <hr>
                        <li><a href="#" id="logout-btn" style="color: #d9534f;">Log Out</a></li>
                    </ul>
                </div>
            </div>
        </div>
"""

modal_html = """
  <!-- Auth Modal -->
  <div class="auth-overlay" id="auth-overlay">
    <div class="auth-modal">
        <button class="auth-close" id="auth-close">&times;</button>
        <div class="auth-tabs" id="auth-tabs">
            <button class="auth-tab active" data-target="login">Log In</button>
            <button class="auth-tab" data-target="signup">Sign Up</button>
        </div>
        
        <!-- Login Form -->
        <form class="auth-form active" id="form-login">
            <div class="input-group">
                <label>Email</label>
                <input type="email" id="login-email" required>
            </div>
            <div class="input-group">
                <label>Password</label>
                <input type="password" id="login-password" required>
            </div>
            <p class="auth-error" id="login-error"></p>
            <button type="submit" class="btn btn-primary" style="width:100%;">Log In</button>
        </form>
        
        <!-- Signup Form -->
        <form class="auth-form" id="form-signup">
            <div class="input-group">
                <label>Username</label>
                <input type="text" id="signup-username" required>
            </div>
            <div class="input-group">
                <label>Email</label>
                <input type="email" id="signup-email" required>
            </div>
            <div class="input-group">
                <label>Password</label>
                <input type="password" id="signup-password" required>
            </div>
            <p class="auth-error" id="signup-error"></p>
            <button type="submit" class="btn btn-primary" style="width:100%;">Create Account</button>
        </form>
    </div>
  </div>
"""

for fname in files:
    if os.path.exists(fname):
        with open(fname, 'r', encoding='utf-8') as f:
            content = f.read()
            
        target_cart_btn = '<a href="#" class="btn btn-secondary cart-toggle-btn"'
        if "user-auth-wrapper" not in content:
            content = content.replace(target_cart_btn, nav_html + "\n        " + target_cart_btn)
            
        if "id=\"auth-overlay\"" not in content:
            content = content.replace("<!-- Global Search Overlay -->", modal_html + "\n  <!-- Global Search Overlay -->")
            
        with open(fname, 'w', encoding='utf-8') as f:
            f.write(content)

print("UI successfully injected into HTML and CSS")
