import re

with open('js/main.js', 'r', encoding='utf-8') as f:
    js = f.read()

# 1. Update checkout payload to include user_id
js = js.replace('body: JSON.stringify({ product_id: p.id })', 
                "body: JSON.stringify({ product_id: p.id, user_id: localStorage.getItem('user_id') })")

js = js.replace('body: JSON.stringify({ product_ids: productIds })', 
                "body: JSON.stringify({ product_ids: productIds, user_id: localStorage.getItem('user_id') })")


# 2. Prevent checkout without login in single item
single_paypal = '''containerEl.innerHTML = '';

    // If completely free, bypass PayPal explicitly'''

single_auth_check = '''containerEl.innerHTML = '';

    if (!localStorage.getItem('user_id')) {
        containerEl.innerHTML = '<button class="btn btn-primary" style="width: 100%; font-size: 18px; margin-bottom: 12px;" onclick="openAuthModal()">Login to Purchase</button>';
        return;
    }

    // If completely free, bypass PayPal explicitly'''
js = js.replace(single_paypal, single_auth_check)

# 3. Prevent checkout without login in cart
cart_paypal = '''containerEl.innerHTML = '';

    // Safety check for 100% free carts'''

cart_auth_check = '''containerEl.innerHTML = '';

    if (!localStorage.getItem('user_id')) {
        containerEl.innerHTML = '<button class="btn btn-primary" style="width: 100%; font-size: 18px;" onclick="openAuthModal()">Login to Purchase</button>';
        return;
    }

    // Safety check for 100% free carts'''
js = js.replace(cart_paypal, cart_auth_check)

# 4. Inject initAuth and loadOrders into DOMContentLoaded
content_loaded = "if (document.getElementById('dynamic-bestsellers-grid')) loadBestsellers();"
if "initAuth();" not in js:
    js = js.replace(content_loaded, content_loaded + "\n    initAuth();\n    if (document.getElementById('dynamic-orders-grid')) loadOrders();")

# 5. Append Auth and Orders Logic
auth_logic = """

// ==========================================
// USER AUTHENTICATION & SESSIONS
// ==========================================
function openAuthModal() {
    const overlay = document.getElementById('auth-overlay');
    if(overlay) overlay.classList.add('open');
}

function initAuth() {
    const authOverlay = document.getElementById('auth-overlay');
    const authClose = document.getElementById('auth-close');
    const authTabs = document.querySelectorAll('.auth-tab');
    const authForms = document.querySelectorAll('.auth-form');
    
    // Auth UI Elements
    const loginBtnNav = document.getElementById('nav-login-btn');
    const userProfileMenu = document.getElementById('nav-profile-menu');
    const userAvatarText = document.getElementById('user-avatar-text');
    const ddUsername = document.getElementById('dd-username');
    const ddEmail = document.getElementById('dd-email');
    const logoutBtn = document.getElementById('logout-btn');
    const userDropdown = document.getElementById('user-dropdown');
    const userAvatarBtn = document.getElementById('user-avatar-btn');
    
    // Helper
    window.openAuthModal = openAuthModal;

    function updateNavUI() {
        const userId = localStorage.getItem('user_id');
        if (!loginBtnNav) return; // safety
        
        if (userId) {
            loginBtnNav.style.display = 'none';
            userProfileMenu.style.display = 'block';
            
            const username = localStorage.getItem('username') || 'User';
            const email = localStorage.getItem('email') || '';
            
            userAvatarText.textContent = username.charAt(0).toUpperCase();
            ddUsername.textContent = username;
            ddEmail.textContent = email;
            
            // Profile page data injection (if on profile page)
            const profId = document.getElementById('profile-id');
            const profUser = document.getElementById('profile-username');
            const profEml = document.getElementById('profile-email');
            if (profId) profId.textContent = userId;
            if (profUser) profUser.textContent = username;
            if (profEml) profEml.textContent = email;
        } else {
            loginBtnNav.style.display = 'block';
            userProfileMenu.style.display = 'none';
        }
    }
    
    updateNavUI(); // Run on boot

    if (loginBtnNav) loginBtnNav.addEventListener('click', openAuthModal);
    if (authClose) authClose.addEventListener('click', () => authOverlay.classList.remove('open'));
    
    // Dropdown toggle
    if (userAvatarBtn) {
        userAvatarBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            userDropdown.classList.toggle('open');
        });
        document.addEventListener('click', () => {
            if(userDropdown && userDropdown.classList.contains('open')) {
                userDropdown.classList.remove('open');
            }
        });
        userDropdown.addEventListener('click', (e) => e.stopPropagation());
    }

    if (logoutBtn) {
        logoutBtn.addEventListener('click', (e) => {
            e.preventDefault();
            localStorage.removeItem('user_id');
            localStorage.removeItem('username');
            localStorage.removeItem('email');
            updateNavUI();
            if (window.location.pathname.includes('orders.html') || window.location.pathname.includes('profile.html')) {
                window.location.href = 'index.html';
            } else {
                window.location.reload(); // Reload to restrict paypal
            }
        });
    }

    // Modal Tabs Switching
    authTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            authTabs.forEach(t => t.classList.remove('active'));
            authForms.forEach(f => f.classList.remove('active'));
            tab.classList.add('active');
            document.getElementById('form-' + tab.dataset.target).classList.add('active');
        });
    });

    // Form Submissions
    const loginForm = document.getElementById('form-login');
    const signupForm = document.getElementById('form-signup');
    
    if (loginForm) {
        loginForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            document.getElementById('login-error').textContent = '';
            const btn = loginForm.querySelector('button');
            btn.disabled = true; btn.textContent = 'Logging in...';
            
            try {
                const res = await fetch('/api/auth/login', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        email: document.getElementById('login-email').value,
                        password: document.getElementById('login-password').value
                    })
                });
                const data = await res.json();
                if (!res.ok) throw new Error(data.error || 'Failed to login');
                
                localStorage.setItem('user_id', data.user_id);
                localStorage.setItem('username', data.username);
                localStorage.setItem('email', data.email);
                
                authOverlay.classList.remove('open');
                updateNavUI();
                
                // If the user originated from a cart or product page missing paypal, reload to render it
                if (document.querySelector('.paypal-buttons') === null) {
                    window.location.reload();
                }
            } catch (err) {
                document.getElementById('login-error').textContent = err.message;
            } finally {
                btn.disabled = false; btn.textContent = 'Log In';
            }
        });
    }

    if (signupForm) {
        signupForm.addEventListener('submit', async (e) => {
            e.preventDefault();
            document.getElementById('signup-error').textContent = '';
            const btn = signupForm.querySelector('button');
            btn.disabled = true; btn.textContent = 'Creating...';
            
            try {
                const res = await fetch('/api/auth/signup', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        username: document.getElementById('signup-username').value,
                        email: document.getElementById('signup-email').value,
                        password: document.getElementById('signup-password').value
                    })
                });
                const data = await res.json();
                if (!res.ok) throw new Error(data.error || 'Failed to signup');
                
                localStorage.setItem('user_id', data.user_id);
                localStorage.setItem('username', data.username);
                localStorage.setItem('email', data.email);
                
                authOverlay.classList.remove('open');
                updateNavUI();
                window.location.reload();
                
            } catch (err) {
                document.getElementById('signup-error').textContent = err.message;
            } finally {
                btn.disabled = false; btn.textContent = 'Create Account';
            }
        });
    }
}

// ==========================================
// ORDERS DASHBOARD
// ==========================================
async function loadOrders() {
    const grid = document.getElementById('dynamic-orders-grid');
    if (!grid) return;
    
    const userId = localStorage.getItem('user_id');
    if (!userId) {
        window.location.href = 'index.html'; // secure redirect
        return;
    }
    
    grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 40px; color: var(--text-muted);">Fetching your premium downloads...</div>';
    
    try {
        const [ordersRes, products] = await Promise.all([
            fetch('/api/orders/' + userId).then(r => r.json()),
            fetchAndCacheProducts()
        ]);
        
        if (!ordersRes || ordersRes.length === 0) {
            grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 40px; color: var(--text-muted); font-size: 18px;">You haven\\'t purchased any templates yet. <br><br> <a href="shop.html" class="btn btn-primary">Browse Shop</a></div>';
            return;
        }
        
        // Filter products that exist in ordersRes array
        const myProducts = products.filter(p => ordersRes.includes(p.id));
        
        let html = '';
        myProducts.forEach(p => {
             const categoryPill = p.category && p.category.toLowerCase() !== 'all' 
                ? `<div class="prod-badge">${p.category.toUpperCase()}</div>` : '';

            // Instead of cart buttons, show Download
            let downloadBtn = '';
            if (p.payment_url && p.payment_url !== '#') {
                downloadBtn = `<button class="btn btn-primary" style="padding: 8px 16px;" onclick="window.open('${p.payment_url}', '_blank')">Download File</button>`;
            } else {
                 downloadBtn = `<button class="btn btn-secondary" style="padding: 8px 16px; opacity:0.5;" disabled>File Unavailable</button>`;
            }

            html += `
                <div class="card prod-card animate-scale-in" data-category="${p.category.toLowerCase()}">
                    <div class="prod-img-wrap" style="cursor: default;">
                        <img src="${p.image}" alt="${p.title}" class="prod-img">
                        ${categoryPill}
                    </div>
                    <div class="prod-details">
                        <div class="prod-header">
                            <h3 class="prod-title">${p.title}</h3>
                            <span class="prod-price">✓ Paid</span>
                        </div>
                        <p class="prod-desc">${p.description}</p>
                        <hr style="border: none; border-top: 1px solid var(--color-border); margin: var(--space-2) 0;">
                        <div style="display: flex; justify-content: flex-end;">
                           ${downloadBtn}
                        </div>
                    </div>
                </div>
            `;
        });
        
        grid.innerHTML = html;
        
    } catch (e) {
        console.error(e);
        grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; color: #d9534f;">Failed to load orders. Please try again.</div>';
    }
}
"""

if "function initAuth()" not in js:
    js += auth_logic

with open('js/main.js', 'w', encoding='utf-8') as f:
    f.write(js)

print("main.js injected with auth functionality.")
