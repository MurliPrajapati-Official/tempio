import os

# Create orders.html and profile.html using shop.html as a layout structure
with open('shop.html', 'r', encoding='utf-8') as f:
    template = f.read()

# Orders.html
orders_content = template.replace('<div class="hero section"', '<div class="hero section" style="padding-bottom: 20px;"')
orders_content = orders_content.replace('<h1>Our Premium Templates</h1>', '<h1>Your Orders</h1>')
orders_content = orders_content.replace('<p class="animate-fade-up delay-1">Explore our full collection</p>', '<p class="animate-fade-up delay-1">Access all your purchased templates here.</p>')
orders_content = orders_content.replace('id="dynamic-product-grid"', 'id="dynamic-orders-grid"')
# Remove sort select from orders
if '<select id="sort"' in orders_content:
    import re
    orders_content = re.sub(r'<select id="sort".*?</select>', '', orders_content, flags=re.DOTALL)

with open('orders.html', 'w', encoding='utf-8') as f:
    f.write(orders_content)

# Profile.html
profile_section = """
<section class="section" style="padding-top: 40px; min-height: 50vh;">
  <div class="container" style="max-width: 600px; margin: 0 auto;">
    <div class="card" style="padding: var(--space-4); text-align: left;">
      <h2 style="margin-bottom: var(--space-3); border-bottom: 2px solid var(--color-border); padding-bottom: 10px;">Your Profile</h2>
      
      <div style="margin-bottom: var(--space-2);">
          <label style="font-weight: 600; color: var(--text-muted); font-size: 14px;">User ID</label>
          <p id="profile-id" style="font-family: monospace; background: var(--color-muted-bg); padding: 8px; border-radius: 4px;">Loading...</p>
      </div>
      
      <div style="margin-bottom: var(--space-2);">
          <label style="font-weight: 600; color: var(--text-muted); font-size: 14px;">Username</label>
          <h3 id="profile-username" style="margin-top: 4px;">Loading...</h3>
      </div>
      
      <div style="margin-bottom: var(--space-3);">
          <label style="font-weight: 600; color: var(--text-muted); font-size: 14px;">Email</label>
          <p id="profile-email" style="font-size: 18px;">Loading...</p>
      </div>
      
      <div style="display: flex; gap: 10px;">
          <a href="orders.html" class="btn btn-primary">View Orders</a>
          <button class="btn btn-secondary" onclick="alert('Settings feature coming soon.')">Settings</button>
      </div>
    </div>
  </div>
</section>
"""

import re
# Replace the whole shop grid body with the profile body
profile_content = template.replace('<h1>Our Premium Templates</h1>', '<h1>Account Settings</h1>')
profile_content = profile_content.replace('<p class="animate-fade-up delay-1">Explore our full collection</p>', '<p class="animate-fade-up delay-1">Manage your account information and preferences.</p>')
profile_content = re.sub(r'<section class="section" id="products-section">.*?</section>', profile_section, profile_content, flags=re.DOTALL)

with open('profile.html', 'w', encoding='utf-8') as f:
    f.write(profile_content)

print("orders.html and profile.html created.")
