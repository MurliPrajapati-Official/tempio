import os

js_path = 'js/main.js'

with open(js_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Add init call into DOMContentLoaded
target = "if (document.getElementById('dynamic-bestsellers-grid')) loadBestsellers();"

if 'initGlobalSearch();' not in content:
    content = content.replace(target, target + '\n    initGlobalSearch();')

append_js = """

// ==========================================
// GLOBAL SEARCH ENGINE (AMAZON-STYLE)
// ==========================================
function initGlobalSearch() {
    const searchBtns = document.querySelectorAll('.search-toggle-btn');
    const searchOverlay = document.getElementById('global-search');
    const searchInput = document.getElementById('global-search-input');
    const searchResults = document.getElementById('global-search-results');
    
    if (!searchOverlay || !searchInput || !searchResults) return;

    // Lottie Initialization
    let searchAnim = null;
    const lottieContainers = document.querySelectorAll('#search-lottie-icon');
    
    // There might be multiple headers (mobile vs desktop), so we deal with the first one or track per button.
    // For simplicity, we just attach animation to all of them if possible. Let's try the first one for now.
    
    let animInstances = [];
    
    if (typeof lottie !== 'undefined') {
        lottieContainers.forEach(container => {
            let anim = lottie.loadAnimation({
                container: container,
                renderer: 'svg',
                loop: false,
                autoplay: false,
                path: 'assets/search-anim.json'
            });
            anim.setSpeed(1.8);
            animInstances.push(anim);
        });
    }

    let searchOpen = false;

    function toggleSearch(e) {
        if (e) e.preventDefault();
        searchOpen = !searchOpen;
        
        if (searchOpen) {
            searchOverlay.classList.add('open');
            document.body.style.overflow = 'hidden'; // prevent scrolling underneath
            animInstances.forEach(anim => {
                anim.setDirection(1);
                anim.play();
            });
            // Auto focus
            setTimeout(() => searchInput.focus(), 100);
            renderSearchResults(searchInput.value);
            
            // Ensure cart is closed when search opens
            const cartDrawer = document.getElementById('cart-drawer');
            const cartOverlayWrapper = document.querySelector('.cart-overlay');
            if (cartDrawer) cartDrawer.classList.remove('open');
            if (cartOverlayWrapper) cartOverlayWrapper.classList.remove('open');
        } else {
            searchOverlay.classList.remove('open');
            document.body.style.overflow = '';
            animInstances.forEach(anim => {
                anim.setDirection(-1);
                anim.play();
            });
        }
    }

    searchBtns.forEach(btn => btn.addEventListener('click', toggleSearch));

    // Close on escape
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && searchOpen) toggleSearch();
    });

    // Close by clicking outside container inner content
    searchOverlay.addEventListener('click', (e) => {
        if (e.target === searchOverlay || e.target.classList.contains('container')) {
            toggleSearch();
        }
    });

    // Search input listener with debouncing
    let debounceTimer;
    searchInput.addEventListener('input', (e) => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(() => {
            renderSearchResults(e.target.value);
        }, 150);
    });

    async function renderSearchResults(query) {
        query = query.toLowerCase().trim();
        
        try {
            let products = await fetchAndCacheProducts();
            
            if (!query) {
                searchResults.innerHTML = '<div class="search-empty-state">Start typing to search for templates, categories, or keywords...</div>';
                return;
            }

            let filtered = [...products];
            
            // Amazon-style Heuristics
            const wantsPopular = query.includes('popular') || query.includes('best') || query.includes('top');
            const wantsRating = query.includes('rating') || query.includes('rated') || query.includes('good');
            
            // Remove those magic keywords from the text matcher to avoid over-filtering
            const searchTerms = query.replace(/(popular|best|top|rating|rated|good)/g, '').trim().split(' ').filter(Boolean);

            if (searchTerms.length > 0) {
                filtered = filtered.filter(p => {
                    const text = `${p.title} ${p.description} ${p.category}`.toLowerCase();
                    return searchTerms.every(term => text.includes(term));
                });
            }

            // NLP Sorting
            if (wantsRating) {
                filtered = filtered.filter(p => p.rating >= 4.0).sort((a,b) => b.rating - a.rating);
            } else if (wantsPopular) {
                filtered = filtered.sort((a,b) => b.sales - a.sales);
            }

            if (filtered.length === 0) {
                searchResults.innerHTML = '<div class="search-empty-state">No matching templates found. Try different keywords!</div>';
            } else {
                searchResults.innerHTML = filtered.slice(0, 12).map(generateProductCard).join('');
            }
            
        } catch (e) {
            console.error(e);
            searchResults.innerHTML = '<div class="search-empty-state">Error loading products.</div>';
        }
    }
}
"""

if 'function initGlobalSearch()' not in content:
    content += append_js

with open(js_path, 'w', encoding='utf-8') as f:
    f.write(content)
print('Updated JS.')
