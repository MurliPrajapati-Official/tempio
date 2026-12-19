import os

files = ['index.html', 'shop.html', 'product.html', 'about.html']

search_btn = '''<button class="btn btn-secondary search-toggle-btn" style="padding: 0; width: 44px; height: 44px; display: flex; align-items: center; justify-content: center; border-radius: var(--radius-btn); border: 1.5px solid var(--color-border-strong);" aria-label="Search">
          <div id="search-lottie-icon" style="width: 28px; height: 28px;"></div>
        </button>
        '''

search_overlay = '''
  <!-- Global Search Overlay -->
  <div class="global-search-overlay" id="global-search">
    <div class="container">
      <div class="search-header-inner">
        <input type="text" id="global-search-input" placeholder="Search templates, business, marketing, popular..." autocomplete="off" aria-label="Search templates">
      </div>
      <div class="search-results-wrapper">
        <div class="search-results-grid" id="global-search-results">
          <!-- Dynamic Results Here -->
        </div>
      </div>
    </div>
  </div>
'''

script_tag = '<script src="https://cdnjs.cloudflare.com/ajax/libs/bodymovin/5.12.2/lottie.min.js"></script>\n  '

for f in files:
    if not os.path.exists(f): continue
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    
    # 1. Add Search Button
    cart_btn = '<a href="#" class="btn btn-secondary cart-toggle-btn"'
    if search_btn not in content:
        content = content.replace(cart_btn, search_btn + cart_btn)
    
    # 2. Add Lottie Script
    target_script = '<script src="js/main.js"></script>'
    if script_tag not in content:
        content = content.replace(target_script, script_tag + target_script)
        
    # 3. Add Search Overlay before Cart Drawer or before script
    if 'global-search-overlay' not in content:
        if '<!-- Cart Drawer -->' in content:
            content = content.replace('<!-- Cart Drawer -->', search_overlay + '\n  <!-- Cart Drawer -->')
        else:
            content = content.replace(target_script, search_overlay + '\n  ' + target_script)

    with open(f, 'w', encoding='utf-8') as file:
        file.write(content)
print('Updated HTML files.')
