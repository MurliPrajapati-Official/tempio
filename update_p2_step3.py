import os
import re

with open('about.html', 'r', encoding='utf-8') as f:
    base = f.read()

# Make sure title is generalized
base = re.sub(r'<title>.*?</title>', '<title>Account | Tempio</title>', base)

settings_main = """  <main class="container" style="padding-bottom: 60px;">
<section class="section" style="padding-top: 40px; min-height: 70vh;">
  <div class="container" style="max-width: 800px; margin: 0 auto;">
    <h1 style="margin-bottom: var(--space-4);">Account Settings</h1>
    
    <div style="display: grid; gap: var(--space-4);">
        <!-- Order History Link -->
        <div class="card" style="padding: var(--space-4);">
            <div style="display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid var(--color-border); padding-bottom: 16px; margin-bottom: 16px;">
                <div>
                    <h2 style="font-size: 20px; font-weight: 700; color: var(--clr-dark); margin-bottom: 4px;">Order History</h2>
                    <p style="color: var(--text-muted); font-size: 14px;">Access past orders, view invoices, and track the status of current orders.</p>
                </div>
            </div>
            <a href="orders.html" class="btn btn-primary">View Past Orders</a>
        </div>
        
        <!-- Notifications Mock -->
        <div class="card" style="padding: var(--space-4);">
            <div style="border-bottom: 1px solid var(--color-border); padding-bottom: 16px; margin-bottom: 16px;">
                <h2 style="font-size: 20px; font-weight: 700; color: var(--clr-dark); margin-bottom: 4px;">Notifications</h2>
                <p style="color: var(--text-muted); font-size: 14px;">Customize preferences for email, SMS, or push notifications.</p>
            </div>
            
            <div style="display: flex; flex-direction: column; gap: 12px;">
                <label style="display: flex; align-items: center; gap: 12px; font-weight: 500; cursor:pointer;">
                    <input type="checkbox" checked style="width: 18px; height: 18px; accent-color: var(--color-primary);"> Email alerts for new template releases
                </label>
                <label style="display: flex; align-items: center; gap: 12px; font-weight: 500; cursor:pointer;">
                    <input type="checkbox" checked style="width: 18px; height: 18px; accent-color: var(--color-primary);"> Email alerts for order updates and receipts
                </label>
                <label style="display: flex; align-items: center; gap: 12px; font-weight: 500; cursor:pointer;">
                    <input type="checkbox" style="width: 18px; height: 18px; accent-color: var(--color-primary);"> SMS Notifications
                </label>
            </div>
            <button class="btn btn-secondary" style="margin-top: 20px;" onclick="alert('Notification preferences saved locally.')">Save Preferences</button>
        </div>
        
        <!-- Wishlist & Favorites Mock -->
        <div class="card" style="padding: var(--space-4);">
            <div style="border-bottom: 1px solid var(--color-border); padding-bottom: 16px; margin-bottom: 16px;">
                <h2 style="font-size: 20px; font-weight: 700; color: var(--clr-dark); margin-bottom: 4px;">Wishlist & Favorites</h2>
                <p style="color: var(--text-muted); font-size: 14px;">Manage saved items you're interested in purchasing later.</p>
            </div>
            <div style="padding: 24px; text-align: center; background: var(--color-surface); border: 1px dashed var(--color-border-strong); border-radius: 8px;">
                <p style="color: var(--text-muted);">You currently have no templates saved to your wishlist.</p>
                <a href="shop.html" class="btn btn-secondary" style="margin-top: 12px;">Browse templates</a>
            </div>
        </div>
    </div>
  </div>
</section>
  </main>"""

profile_main = """  <main class="container" style="padding-bottom: 60px;">
<section class="section" style="padding-top: 40px; min-height: 50vh;">
  <div class="container" style="max-width: 600px; margin: 0 auto;">
    <div class="card" style="padding: var(--space-4); text-align: left;">
      <h2 style="margin-bottom: var(--space-3); border-bottom: 2px solid var(--color-border); padding-bottom: 10px;">Your Profile Dashboard</h2>
      
      <div style="margin-bottom: var(--space-2);">
          <label style="font-weight: 600; color: var(--text-muted); font-size: 14px;">Master User ID</label>
          <p id="profile-id" style="font-family: monospace; background: var(--color-surface); padding: 8px; border-radius: 4px; border: 1px solid var(--color-border);">Loading...</p>
          <p style="font-size: 12px; color: var(--text-muted); margin-top: 4px;">This is your unique platform identifier. Do not share this.</p>
      </div>
      
      <div style="margin-bottom: var(--space-2); margin-top: 24px;">
          <label style="font-weight: 600; color: var(--text-muted); font-size: 14px;">Username</label>
          <h3 id="profile-username" style="margin-top: 4px; font-size: 24px;">Loading...</h3>
      </div>
      
      <div style="margin-bottom: var(--space-3);">
          <label style="font-weight: 600; color: var(--text-muted); font-size: 14px;">Registered Email Address</label>
          <p id="profile-email" style="font-size: 18px;">Loading...</p>
      </div>
    </div>
  </div>
</section>
  </main>"""

orders_main = """  <main class="container" style="padding-bottom: 60px;">
<section class="section" style="padding-top: 40px; min-height: 60vh;">
  <div class="container" style="max-width: 900px; margin: 0 auto;">
    <div class="shop-title" style="text-align: left; margin-bottom: 32px;">
        <a href="settings.html" class="btn btn-secondary"
          style="padding: 8px 16px; margin-bottom: 24px; border-radius: 30px; display: inline-flex; width: auto;">&larr;
          Back to Settings</a>
        <h1 style="font-size: 36px; margin-bottom: 8px;">Order History</h1>
        <p style="color: var(--text-muted); font-size: 16px;">View all the premium templates you've acquired.</p>
    </div>
    
    <!-- Dynamic List Layout renders here via main.js -->
    <div id="dynamic-orders-grid" style="margin-top: 24px;">
        <div class="loader-container">
          <div class="spinner"></div>
        </div>
    </div>
  </div>
</section>
  </main>"""

with open('settings.html', 'w', encoding='utf-8') as f:
    f.write(re.sub(r'<main class="container">.*?</main>', settings_main, base, flags=re.DOTALL))

with open('profile.html', 'w', encoding='utf-8') as f:
    f.write(re.sub(r'<main class="container">.*?</main>', profile_main, base, flags=re.DOTALL))

with open('orders.html', 'w', encoding='utf-8') as f:
    f.write(re.sub(r'<main class="container">.*?</main>', orders_main, base, flags=re.DOTALL))

print("Created 3 explicit HTML pages safely.")
