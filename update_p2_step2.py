import os

html_files = ['index.html', 'shop.html', 'product.html', 'about.html', 'orders.html', 'profile.html']
for fn in html_files:
    if not os.path.exists(fn): continue
    with open(fn, 'r', encoding='utf-8') as f:
        content = f.read()
    
    old_dropdown = """<ul class="dropdown-links">
                        <li><a href="profile.html">Profile Info</a></li>
                        <li><a href="orders.html">Your Orders</a></li>
                        <li><a href="#" style="opacity: 0.5; pointer-events: none;">Settings</a></li>
                        <hr>
                        <li><a href="#" id="logout-btn" style="color: #d9534f;">Log Out</a></li>
                    </ul>"""
                    
    new_dropdown = """<ul class="dropdown-links">
                        <li><a href="profile.html">Profile Info</a></li>
                        <li><a href="settings.html">Settings</a></li>
                        <hr>
                        <li><a href="#" id="logout-btn" style="color: #d9534f;">Log Out</a></li>
                    </ul>"""
                    
    content = content.replace(old_dropdown, new_dropdown)
    
    with open(fn, 'w', encoding='utf-8') as f:
        f.write(content)

print("Dropdown logic updated in HTML files.")
