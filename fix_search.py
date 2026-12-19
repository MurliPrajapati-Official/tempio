import os

# 1. Update HTML files for favicon
files = ['index.html', 'shop.html', 'product.html', 'about.html']
favicon_tag = '<link type="image/png" sizes="32x32" rel="icon" href="icons8-search-forma-thin-sharp-32.png">'

for f in files:
    if not os.path.exists(f): continue
    with open(f, 'r', encoding='utf-8') as file:
        content = file.read()
    
    if favicon_tag not in content:
        content = content.replace('</head>', '  ' + favicon_tag + '\n</head>')
        with open(f, 'w', encoding='utf-8') as file:
            file.write(content)

# 2. Update JS file for click-outside
js_path = 'js/main.js'
with open(js_path, 'r', encoding='utf-8') as file:
    content = file.read()

old_click = '''    // Close by clicking outside container inner content
    searchOverlay.addEventListener('click', (e) => {
        if (e.target === searchOverlay || e.target.classList.contains('container')) {
            toggleSearch();
        }
    });'''

new_click = '''    // Close by clicking outside container inner content or empty empty-state
    searchOverlay.addEventListener('click', (e) => {
        if (e.target === searchOverlay || 
            e.target.classList.contains('container') ||
            e.target.classList.contains('search-results-wrapper') ||
            e.target.classList.contains('search-results-grid') ||
            e.target.classList.contains('search-empty-state')) {
            toggleSearch();
        }
    });'''

if old_click in content:
    content = content.replace(old_click, new_click)
    with open(js_path, 'w', encoding='utf-8') as file:
        file.write(content)

print('Updated everything.')
