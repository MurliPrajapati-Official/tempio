document.addEventListener('DOMContentLoaded', () => {

    // ── Particle Canvas Loop Animation ──
    initParticles();

    // ── Scroll-reveal ──
    initScrollReveal();

    // ── Animated Stats Counter ──
    initStatsCounter();

    // ── Testimonials Carousel ──
    initTestimonialsCarousel();

    // ── Header scroll shadow + scroll-hide/show drawer animation ──
    const header = document.querySelector('.header');
    if (header) {
        let lastScrollY = window.scrollY;
        let ticking = false;

        window.addEventListener('scroll', () => {
            if (!ticking) {
                requestAnimationFrame(() => {
                    const currentY = window.scrollY;
                    const scrollingDown = currentY > lastScrollY;
                    const pastThreshold = currentY > 100;

                    // Add/remove scrolled class for shadow
                    header.classList.toggle('scrolled', currentY > 10);

                    // Hide on scroll down (past threshold), show on scroll up
                    if (scrollingDown && pastThreshold) {
                        header.classList.add('header--hidden');
                        // Also close mobile nav if it's open
                        const navL = document.querySelector('.nav-links');
                        if (navL && navL.classList.contains('open')) {
                            navL.classList.remove('open');
                            const mBtn = document.querySelector('.mobile-menu-btn');
                            if (mBtn) mBtn.textContent = '☰';
                        }
                    } else if (!scrollingDown) {
                        header.classList.remove('header--hidden');
                    }

                    lastScrollY = currentY;
                    ticking = false;
                });
                ticking = true;
            }
        }, { passive: true });
    }

    // ── Mobile menu — CSS class-based toggle ──
    const mobileMenuBtn = document.querySelector('.mobile-menu-btn');
    const navLinks = document.querySelector('.nav-links');
    if (mobileMenuBtn && navLinks) {
        mobileMenuBtn.addEventListener('click', () => {
            navLinks.classList.toggle('open');
            mobileMenuBtn.textContent = navLinks.classList.contains('open') ? '✕' : '☰';
        });
        window.addEventListener('resize', () => {
            if (window.innerWidth > 768) {
                navLinks.classList.remove('open');
                mobileMenuBtn.textContent = '☰';
            }
        });
    }

    // ── Cart overlay click-outside-to-close ──
    const cartOverlay = document.querySelector('.cart-overlay');
    if (cartOverlay) {
        cartOverlay.addEventListener('click', closeCart);
    }

    // ── Bootstrapping App Data ──
    fetchCart();

    // ── Page Routing based on containers ──
    if (document.getElementById('dynamic-product-grid')) {
        loadProducts();
        const sortSelect = document.getElementById('sort');
        if (sortSelect) sortSelect.addEventListener('change', loadProducts);
    }
    if (document.getElementById('dynamic-bestsellers-grid')) loadBestsellers();
    initAuth();
    if (document.getElementById('dynamic-orders-grid')) loadOrders();
    initGlobalSearch();
    if (document.getElementById('dynamic-product-main')) loadProductDetails();
});

// ==========================================
// PARTICLE CANVAS AMBIENT ANIMATION
// ==========================================
function initParticles() {
    const canvas = document.createElement('canvas');
    canvas.id = 'tempio-particles';
    document.body.insertBefore(canvas, document.body.firstChild);
    const ctx = canvas.getContext('2d');

    let W = window.innerWidth, H = window.innerHeight;
    canvas.width = W; canvas.height = H;

    const PALETTE = ['#AEB784', '#E3DBBB', '#41431B', '#C8B99A'];
    const COUNT = Math.min(60, Math.floor(W * 0.04));

    const particles = Array.from({ length: COUNT }, () => ({
        x: Math.random() * W,
        y: Math.random() * H,
        r: Math.random() * 2.5 + 0.8,
        dx: (Math.random() - 0.5) * 0.35,
        dy: (Math.random() - 0.5) * 0.35,
        alpha: Math.random() * 0.45 + 0.10,
        color: PALETTE[Math.floor(Math.random() * PALETTE.length)]
    }));

    function drawConnections() {
        const maxDist = 140;
        for (let i = 0; i < particles.length; i++) {
            for (let j = i + 1; j < particles.length; j++) {
                const dx = particles[i].x - particles[j].x;
                const dy = particles[i].y - particles[j].y;
                const dist = Math.sqrt(dx * dx + dy * dy);
                if (dist < maxDist) {
                    ctx.beginPath();
                    ctx.strokeStyle = `rgba(174,183,132,${0.12 * (1 - dist / maxDist)})`;
                    ctx.lineWidth = 0.6;
                    ctx.moveTo(particles[i].x, particles[i].y);
                    ctx.lineTo(particles[j].x, particles[j].y);
                    ctx.stroke();
                }
            }
        }
    }

    function animate() {
        ctx.clearRect(0, 0, W, H);
        drawConnections();
        particles.forEach(p => {
            p.x += p.dx; p.y += p.dy;
            if (p.x < -10) p.x = W + 10;
            if (p.x > W + 10) p.x = -10;
            if (p.y < -10) p.y = H + 10;
            if (p.y > H + 10) p.y = -10;
            ctx.beginPath();
            ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
            ctx.fillStyle = p.color;
            ctx.globalAlpha = p.alpha;
            ctx.fill();
            ctx.globalAlpha = 1;
        });
        requestAnimationFrame(animate);
    }

    animate();

    window.addEventListener('resize', () => {
        W = canvas.width = window.innerWidth;
        H = canvas.height = window.innerHeight;
    }, { passive: true });
}

// ==========================================
// SCROLL REVEAL
// ==========================================
function initScrollReveal() {
    const targets = document.querySelectorAll(
        '.section-header, .cat-card, .prod-card, .benefit-item, .step, .stat-item, .service-card, .value-card, .stat-counter-item, .testimonial-slide'
    );
    targets.forEach((el, i) => {
        el.classList.add('reveal');
        el.style.transitionDelay = (i % 6) * 0.07 + 's';
    });

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('revealed');
                observer.unobserve(entry.target);
            }
        });
    }, { threshold: 0.12 });

    targets.forEach(el => observer.observe(el));
}

// ==========================================
// ANIMATED STATS COUNTER
// ==========================================
function initStatsCounter() {
    const counters = document.querySelectorAll('.stat-counter-item[data-target]');
    if (!counters.length) return;

    const animate = (el) => {
        const target = parseInt(el.dataset.target);
        const suffix = el.dataset.suffix || '';
        const numEl = el.querySelector('.stat-counter-number');
        if (!numEl) return;

        // Special case: pre-set override values
        if (el.dataset.override) { numEl.innerHTML = el.dataset.override; return; }

        const duration = 1800;
        const step = 16;
        const steps = duration / step;
        let current = 0;
        const increment = target / steps;

        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                current = target;
                clearInterval(timer);
            }
            const display = target >= 1000
                ? (current / 1000).toFixed(1).replace(/\.0$/, '') + 'K'
                : Math.floor(current);
            numEl.textContent = display + suffix;
        }, step);
    };

    const obs = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                animate(entry.target);
                obs.unobserve(entry.target);
            }
        });
    }, { threshold: 0.5 });

    counters.forEach(el => obs.observe(el));
}

// ==========================================
// TESTIMONIALS CAROUSEL
// ==========================================
function initTestimonialsCarousel() {
    const track = document.getElementById('testimonials-track');
    const dotsContainer = document.getElementById('testimonial-dots');
    const prevBtn = document.getElementById('prevTestimonial');
    const nextBtn = document.getElementById('nextTestimonial');
    if (!track) return;

    const slides = track.querySelectorAll('.testimonial-slide');
    let current = 0;
    let autoTimer = null;

    // Build dots
    slides.forEach((_, i) => {
        const dot = document.createElement('button');
        dot.className = 'testimonial-dot' + (i === 0 ? ' active' : '');
        dot.setAttribute('aria-label', 'Go to slide ' + (i + 1));
        dot.addEventListener('click', () => goTo(i));
        if (dotsContainer) dotsContainer.appendChild(dot);
    });

    function goTo(index) {
        current = (index + slides.length) % slides.length;
        track.style.transform = `translateX(-${current * 100}%)`;
        if (dotsContainer) {
            dotsContainer.querySelectorAll('.testimonial-dot').forEach((d, i) => {
                d.classList.toggle('active', i === current);
            });
        }
    }

    function startAuto() {
        autoTimer = setInterval(() => goTo(current + 1), 5000);
    }

    function stopAuto() { clearInterval(autoTimer); }

    if (prevBtn) prevBtn.addEventListener('click', () => { stopAuto(); goTo(current - 1); startAuto(); });
    if (nextBtn) nextBtn.addEventListener('click', () => { stopAuto(); goTo(current + 1); startAuto(); });

    startAuto();
}

// ==========================================
// CART API LOGIC
// ==========================================
async function fetchCart() {
    try {
        const timestamp = Date.now();
        const res = await fetch('/api/cart?t=' + timestamp);
        if (!res.ok) return;
        const data = await res.json();
        updateCartUI(data);
    } catch (e) { console.log('Backend sync error', e); }
}

async function addToCart(productId) {
    try {
        const res = await fetch('/api/cart', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ id: productId })
        });
        const data = await res.json();
        if (data.success) {
            fetchCart();
            openCart();
        }
    } catch (e) { console.error(e); }
}

async function removeFromCart(productId) {
    try {
        const timestamp = Date.now();
        const res = await fetch(`/api/cart?id=${productId}&t=${timestamp}`, { method: 'DELETE' });
        if ((await res.json()).success) {
            fetchCart();
        }
    } catch (e) { console.error(e); }
}

function updateCartUI(data) {
    const cartBadges = document.querySelectorAll('.cart-count');
    cartBadges.forEach(el => el.textContent = '(' + data.count + ')');

    const cartItemsContainer = document.getElementById('cart-items');
    const cartFooter = document.querySelector('.cart-footer');
    if (!cartItemsContainer) return;

    if (data.items.length === 0) {
        cartItemsContainer.innerHTML = '<div class="cart-empty"><div class="empty-icon">&#128722;</div><p>Your cart is empty.</p><a href="shop.html" class="btn btn-secondary" style="margin-top:8px;">Browse Templates</a></div>';
        if (cartFooter) {
            cartFooter.innerHTML = `
                <div class="cart-total-row grand"><span>Total</span><span id="cart-total">$0</span></div>
                <button class="cart-checkout-btn" disabled style="opacity:0.5; cursor:not-allowed;">Checkout &rarr;</button>
              `;
            cartFooter.style.display = 'block';
        }
        return;
    }

    cartItemsContainer.innerHTML = data.items.map(item => `
          <div class="cart-item">
              <a href="product.html?id=${item.product.id}" style="display:block; flex-shrink:0;">
                 <img src="${item.product.image}" class="cart-item-img" alt="${item.product.title}" onerror="this.src='data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAlIiBoZWlnaHQ9IjEwMCUiPjxyZWN0IHdpZHRoPSIxMDAlIiBoZWlnaHQ9IjEwMCUiIGZpbGw9IiNFM0RCQkIiLz48L3N2Zz4';">
              </a>
              <div class="cart-item-info">
                  <a href="product.html?id=${item.product.id}" style="text-decoration:none;">
                    <div class="cart-item-title">${item.product.title}</div>
                  </a>
                  <div class="cart-item-price">$${item.product.price} <span style="font-weight:400;color:var(--text-muted);font-size:13px;">x ${item.quantity}</span></div>
              </div>
              <button class="cart-remove-btn" onclick="removeFromCart('${item.product.id}')">&times;</button>
          </div>
      `).join('');

    // Inject Dynamic PayPal Cart Checkout directly into footer
    if (cartFooter) {
        cartFooter.style.display = 'block';
        cartFooter.innerHTML = `
            <div class="cart-total-row grand"><span>Total</span><span id="cart-total">$${data.total}</span></div>
            <div id="cart-paypal-container" style="margin-top: 16px;"></div>
          `;

        // Lazily load the PayPal SDK explicitly if it doesn't exist globally yet
        const scriptId = 'paypal-sdk';
        if (!document.getElementById(scriptId)) {
            const script = document.createElement('script');
            script.id = scriptId;
            script.src = "https://www.paypal.com/sdk/js?client-id=AdHQ7Mt37QOayssjAQf_2ehjaC9LOwt1n7but4LBV4dWEQ4RfN2N61pZ1-4ail4E5O2Fuwab7Z2K_jlC&currency=USD";
            script.onload = () => initCartPayPalButton(data);
            document.head.appendChild(script);
        } else {
            initCartPayPalButton(data);
        }
    }
}

function toggleCart() {
    const drawer = document.getElementById('cart-drawer');
    const overlay = document.querySelector('.cart-overlay');
    if (drawer) {
        const isOpen = drawer.classList.toggle('open');
        if (overlay) overlay.classList.toggle('open', isOpen);
        if (isOpen) fetchCart();
    }
}
function openCart() {
    const drawer = document.getElementById('cart-drawer');
    const overlay = document.querySelector('.cart-overlay');
    if (drawer) { drawer.classList.add('open'); }
    if (overlay) { overlay.classList.add('open'); }
}
function closeCart() {
    const drawer = document.getElementById('cart-drawer');
    const overlay = document.querySelector('.cart-overlay');
    if (drawer) { drawer.classList.remove('open'); }
    if (overlay) { overlay.classList.remove('open'); }
}

// Event Delegation
document.addEventListener('click', e => {
    const addBtn = e.target.closest('.add-to-cart-btn');
    if (addBtn) {
        e.preventDefault();
        const id = addBtn.dataset.id;
        if (id) addToCart(id);
    }
    if (e.target.closest('.cart-toggle-btn')) {
        e.preventDefault();
        toggleCart();
    }
    if (e.target.closest('.cart-close-btn') || e.target.classList.contains('cart-overlay')) {
        closeCart();
    }
});

// ==========================================
// DYNAMIC RENDERING HELPERS
// ==========================================
function generateProductCard(p) {
    const list = getWishlistCookies();
    const isWished = list.includes(p.id);
    const wishBg = isWished ? 'rgba(217,83,79,0.1)' : 'white';
    const wishFill = isWished ? '#d9534f' : 'none';
    const wishStroke = isWished ? '#d9534f' : '#888';
    const wishTransform = isWished ? 'rotate(0deg) scale(1.1)' : 'rotate(10deg)';

    return `
      <article class="card prod-card" style="cursor: pointer; position: relative;" onclick="if(!event.target.closest('.add-to-cart-btn') && !event.target.closest('.wishlist-btn')) window.location.href='product.html?id=${p.id}';">
        <button class="wishlist-btn wishlist-overlay-btn" id="btn-wishlist-card-${p.id}" onclick="event.stopPropagation(); toggleWishlist('${p.id}'); syncGlobalWishlistBtns('${p.id}');" title="Add to Wishlist" style="position: absolute; top: 12px; right: 12px; z-index: 10; width: 36px; height: 36px; display: flex; align-items: center; justify-content: center; font-size: 18px; border-radius: 50%; background: ${wishBg}; border: 1.5px solid var(--color-border); box-shadow: 0 4px 6px rgba(0,0,0,0.05); transform: ${wishTransform}; transition: all 0.2s; cursor: pointer;">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="${wishFill}" stroke="${wishStroke}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path>
          </svg>
        </button>
        <div class="prod-img-wrap">
          <img src="${p.image}" class="prod-img" alt="${p.title}" onerror="this.src='data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAlIiBoZWlnaHQ9IjEwMCUiPjxyZWN0IHdpZHRoPSIxMDAlIiBoZWlnaHQ9IjEwMCUiIGZpbGw9IiNFM0RCQkIiLz48L3N2Zz4';">
          <div class="prod-img-overlay"></div>
          <span class="prod-overlay-cta">View Details →</span>
        </div>
        <div class="prod-info">
          <h3 class="prod-title">${p.title}</h3>
          <div class="prod-price-row">
            <span class="prod-price">$${p.price}</span>
            <span class="prod-rating">★ ${p.rating}</span>
          </div>
          <div class="prod-actions" style="display: flex; gap: 8px; align-items: center;">
            <a href="product.html?id=${p.id}" class="btn btn-secondary" style="flex: 1; padding: 10px 12px;">Buy Now</a>
            <button class="btn btn-primary add-to-cart-btn" data-id="${p.id}" style="padding: 10px; flex-shrink: 0; width: 42px; height: 42px; display: flex; align-items: center; justify-content: center; border: 1.5px solid var(--clr-dark); border-radius: var(--radius-sm);" title="Add to Cart">
              <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                <circle cx="9" cy="21" r="1"></circle><circle cx="20" cy="21" r="1"></circle><path d="M1 1h4l2.68 13.39a2 2 0 0 0 2 1.61h9.72a2 2 0 0 0 2-1.61L23 6H6"></path>
              </svg>
            </button>
          </div>
        </div>
      </article>
      `;
}

window.syncGlobalWishlistBtns = function (pid) {
    syncWishlistBtnUI(pid);
    const list = getWishlistCookies();
    const isWished = list.includes(pid);
    const cardBtn = document.getElementById('btn-wishlist-card-' + pid);

    if (cardBtn) {
        if (isWished) {
            cardBtn.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="#d9534f" stroke="#d9534f" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>';
            cardBtn.style.background = 'rgba(217,83,79,0.1)';
            cardBtn.style.transform = 'rotate(0deg) scale(1.1)';
        } else {
            cardBtn.innerHTML = '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#888" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>';
            cardBtn.style.background = 'white';
            cardBtn.style.transform = 'rotate(10deg)';
        }
    }
};

// 0. Fetch and Cache Products
async function fetchAndCacheProducts() {
    const CACHE_KEY = 'tempio_products';

    // Clear cache on explicit reload/refresh
    const navEntries = performance.getEntriesByType("navigation");
    if (navEntries.length > 0 && navEntries[0].type === "reload") {
        sessionStorage.removeItem(CACHE_KEY);
    }

    // Return cached products if they exist
    const cached = sessionStorage.getItem(CACHE_KEY);
    if (cached) {
        return JSON.parse(cached);
    }

    // Fetch fresh data
    const res = await fetch(`/api/products?t=${Date.now()}`);
    if (!res.ok) throw new Error("fetch failed");
    const products = await res.json();

    // Store in session (lasts until tab closes)
    sessionStorage.setItem(CACHE_KEY, JSON.stringify(products));
    return products;
}

// 1. Load Shop Page products
async function loadProducts() {
    const grid = document.getElementById('dynamic-product-grid');
    const urlParams = new URLSearchParams(window.location.search);
    const category = urlParams.get('category') || 'all';
    const maxPrice = urlParams.get('max_price') || '500';
    const ratingFilter = urlParams.get('rating') || '0';
    const sortSelect = document.getElementById('sort');
    const sort = sortSelect ? sortSelect.value : 'popular';

    // Setup Price Slider UI
    const priceSlider = document.getElementById('price-slider');
    const priceDisplay = document.getElementById('price-display');
    if (priceSlider && priceDisplay) {
        priceSlider.value = maxPrice;
        priceDisplay.textContent = '$' + maxPrice;

        priceSlider.addEventListener('input', (e) => {
            priceDisplay.textContent = '$' + e.target.value;
        });
    }

    try {
        let products = await fetchAndCacheProducts();

        // Client-side filtering
        if (category && category !== 'all') {
            const searchCat = category.toLowerCase();
            products = products.filter(p => p.category && p.category.toLowerCase().includes(searchCat));
        }
        if (maxPrice) {
            products = products.filter(p => p.price <= parseFloat(maxPrice));
        }
        if (ratingFilter && ratingFilter !== '0') {
            products = products.filter(p => p.rating >= parseFloat(ratingFilter));
        }

        // Client-side sorting
        if (sort === 'price-asc') products.sort((a, b) => a.price - b.price);
        else if (sort === 'price-desc') products.sort((a, b) => b.price - a.price);
        else if (sort === 'popular') products.sort((a, b) => b.sales - a.sales);
        else if (sort === 'newest') products.reverse();

        if (products.length === 0) grid.innerHTML = '<p style="text-align:center; grid-column: 1/-1;">No products found in this category.</p>';
        else grid.innerHTML = products.map(generateProductCard).join('');

        // Pre-fill the sidebar form to match URL
        const catRadio = document.querySelector(`input[name="category"][value="${category}"]`);
        if (catRadio) catRadio.checked = true;

        const rateRadio = document.querySelector(`input[name="rating"][value="${ratingFilter}"]`);
        if (rateRadio) rateRadio.checked = true;
    } catch (e) {
        grid.innerHTML = '<div class="loader-container"><p style="color:var(--text-muted)">Could not load products. Please try again.</p></div>';
    }
}

// 2. Load Homepage Bestsellers
async function loadBestsellers() {
    const grid = document.getElementById('dynamic-bestsellers-grid');
    try {
        let products = await fetchAndCacheProducts();
        products.sort((a, b) => b.sales - a.sales);
        products = products.slice(0, 4); // Show top 4

        if (products.length === 0) grid.innerHTML = '<p style="text-align:center; grid-column: 1/-1;">No products found.</p>';
        else grid.innerHTML = products.map(generateProductCard).join('');
    } catch (e) {
        grid.innerHTML = '<div class="loader-container"><p style="color:var(--text-muted)">Products currently unavailable.</p></div>';
    }
}

// 3. Load Product Details page
async function loadProductDetails() {
    const mainBlock = document.getElementById('dynamic-product-main');
    const urlParams = new URLSearchParams(window.location.search);
    const id = urlParams.get('id');

    if (!id) {
        mainBlock.innerHTML = '<p style="text-align:center; padding: 100px;">Product not found.</p>';
        return;
    }

    try {
        const products = await fetchAndCacheProducts();
        const p = products.find(prod => prod.id === id);

        if (!p) {
            mainBlock.innerHTML = '<p style="text-align:center; padding: 100px;">Product not found.</p>';
            return;
        }

        document.title = p.title + " | Tempio";

        mainBlock.innerHTML = `
          <div class="container" style="padding-top: 40px; padding-bottom: 0;">
             <a href="shop.html" class="btn btn-secondary" style="padding: 8px 16px; border-radius: 30px; display: inline-flex; width: auto;">&larr; Back to Shop</a>
          </div>
          <section class="container product-hero" style="margin-top: 24px;">
            <div class="prod-gallery">
              <img src="${p.image}" class="main-preview" alt="${p.title}" onerror="this.src='data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIxMDAlIiBoZWlnaHQ9IjEwMCUiPjxyZWN0IHdpZHRoPSIxMDAlIiBoZWlnaHQ9IjEwMCUiIGZpbGw9IiNmOGZhZmMiLz48L3N2Zz4';">
              
              <!-- Refactored Interactive Thumbnail Gallery -->
              <div class="thumbnail-list">
                <img src="${p.image}" class="thumb active" alt="Thumb 1">
                <img src="${p.image}" class="thumb" alt="Thumb 2" style="filter: brightness(0.9);">
                <img src="${p.image}" class="thumb" alt="Thumb 3" style="filter: brightness(0.8);">
              </div>
            </div>
            
            <div class="prod-details">
              <div class="prod-badges">
                <span class="badge" style="background:#e2e8f0; color:var(--text-main);">${p.category.toUpperCase()}</span>
                ${p.rating > 4.7 ? '<span class="badge badge-bestseller">🔥 Top Rated</span>' : ''}
              </div>
              <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 8px;">
                <h1 class="prod-title" style="margin-bottom: 0;">${p.title}</h1>
                <button class="btn btn-secondary wishlist-btn" id="btn-wishlist-${p.id}" onclick="toggleWishlist('${p.id}')" title="Add to Wishlist" style="display:flex; align-items:center; justify-content:center; width:44px; height:44px; flex-shrink:0; background: transparent; border: 1.5px solid var(--color-border); border-radius: 50%; color: #d9534f; cursor: pointer; transform: rotate(10deg); transition: transform 0.2s, background 0.2s;">
                   <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#666" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>
                </button>
              </div>
              <div class="prod-price-large" style="margin-top: 12px;">$${p.price}</div>
              <div style="display: flex; gap: 8px;">
                <span style="color: #f59e0b;">★ ${p.rating}</span>
                <span style="font-size: 14px; color: var(--text-muted);">from verified reviews</span>
              </div>
              
              <div class="content-section" style="padding: 24px 0;">
                <p style="white-space: pre-wrap; font-size: 16px; line-height: 1.6; align-items: left;">${p.description || "No description provided."}</p>
              </div>
      
              <div class="prod-actions-main">
                <div id="paypal-button-container" style="margin-bottom: 8px;"></div>
                <div id="free-download-container" style="margin-bottom: 8px;"></div>
                <button class="btn btn-secondary add-to-cart-btn" data-id="${p.id}" style="width: 100%; padding: 16px; font-size: 18px;">Add to Cart</button>
              </div>
              
              <div class="trust-icons">
                <span>🔒 Secure Checkout</span>
                <span>💳 Instant Access</span>
                <span>✉️ Auto Delivery</span>
              </div>
            </div>
          </section>
          
          <!-- UNIFIED REVIEWS & COMMENTS SECTION -->
          <section class="container reviews-section">
            <div class="reviews-card">
              <!-- Header: Title + Average -->
              <div class="reviews-header">
                <h2 class="reviews-header-title">Reviews & Comments <span class="review-count-text" id="review-count-badge">(0)</span></h2>
                <div class="reviews-header-avg" id="dynamic-star-average"></div>
              </div>

              <!-- Tabs -->
              <div class="reviews-tabs">
                <button class="reviews-tab-btn active" data-tab="reviews-feed-panel" onclick="switchReviewTab(this)">📝 All Reviews</button>
                <button class="reviews-tab-btn" data-tab="write-review-panel" onclick="switchReviewTab(this)">✍️ Write a Review</button>
              </div>

              <!-- Tab Panel: Reviews Feed -->
              <div class="reviews-tab-panel active" id="reviews-feed-panel">
                <div class="reviews-feed" id="reviews-list-container">
                  <div class="loader-container" style="padding: 24px;"><div class="spinner"></div></div>
                </div>
              </div>

              <!-- Tab Panel: Write Review -->
              <div class="reviews-tab-panel" id="write-review-panel">
                <div class="review-form-wrapper">
                  <h3 class="review-form-label">Share Your Experience</h3>
                  <form id="submit-review-form" onsubmit="window.submitReview(event, '${p.id}')">
                    <div class="review-form-user">
                      Posting as: <strong>${localStorage.getItem('username') || 'Guest'}</strong>
                    </div>

                    <!-- Star Rating Picker -->
                    <div>
                      <p class="star-rating-label">Your Rating</p>
                      <div class="star-picker" id="star-picker">
                        <span class="star-pick" data-val="1">&#9733;</span>
                        <span class="star-pick" data-val="2">&#9733;</span>
                        <span class="star-pick" data-val="3">&#9733;</span>
                        <span class="star-pick" data-val="4">&#9733;</span>
                        <span class="star-pick" data-val="5">&#9733;</span>
                      </div>
                      <input type="hidden" id="rev-rating" value="5">
                    </div>

                    <textarea id="rev-comment" class="review-textarea" placeholder="How did this template help you? Share your thoughts..." rows="5"></textarea>
                    <button type="submit" id="submit-rev-btn" class="btn btn-primary" style="width: 100%;">Submit Review</button>
                    <div id="rev-msg" class="review-form-msg"></div>
                  </form>
                </div>
              </div>
            </div>
          </section>
          `;

        // ── Star picker interaction ──
        const starPicks = document.querySelectorAll('.star-pick');
        const ratingInput = document.getElementById('rev-rating');
        let selectedRating = 5;
        // Default: all 5 stars filled
        starPicks.forEach(s => s.style.color = '#C8A84B');
        starPicks.forEach(star => {
            star.addEventListener('mouseenter', () => {
                const val = parseInt(star.dataset.val);
                starPicks.forEach(s => {
                    s.style.color = parseInt(s.dataset.val) <= val ? '#C8A84B' : 'rgba(65,67,27,0.25)';
                });
            });
            star.addEventListener('mouseleave', () => {
                starPicks.forEach(s => {
                    s.style.color = parseInt(s.dataset.val) <= selectedRating ? '#C8A84B' : 'rgba(65,67,27,0.25)';
                });
            });
            star.addEventListener('click', () => {
                selectedRating = parseInt(star.dataset.val);
                if (ratingInput) ratingInput.value = selectedRating;
                starPicks.forEach(s => {
                    s.style.color = parseInt(s.dataset.val) <= selectedRating ? '#C8A84B' : 'rgba(65,67,27,0.25)';
                });
            });
        });
        if (ratingInput) ratingInput.value = 5;

        fetchAndRenderReviews(p.id);

        // Attach Thumbnail Interactivity!
        const mainPreview = document.querySelector('.main-preview');
        const thumbs = document.querySelectorAll('.thumb');
        if (mainPreview && thumbs.length > 0) {
            thumbs.forEach(thumb => {
                thumb.addEventListener('click', function () {
                    thumbs.forEach(t => t.classList.remove('active'));
                    this.classList.add('active');
                    mainPreview.src = this.src; // Toggles the main image view
                });
            });
        }

        // Render Real PayPal Checkout (or Free Download if $0)
        if (p.price > 0) {
            const scriptId = 'paypal-sdk';
            if (!document.getElementById(scriptId)) {
                const script = document.createElement('script');
                script.id = scriptId;
                script.src = "https://www.paypal.com/sdk/js?client-id=AdHQ7Mt37QOayssjAQf_2ehjaC9LOwt1n7but4LBV4dWEQ4RfN2N61pZ1-4ail4E5O2Fuwab7Z2K_jlC&currency=USD";
                script.onload = () => initPayPalButton(p);
                document.head.appendChild(script);
            } else {
                // Script already injected previously, just render
                initPayPalButton(p);
            }
        } else {
            document.getElementById('free-download-container').innerHTML = `<button class="btn btn-primary" style="width: 100%; padding: 16px; font-size: 18px;" onclick="handleSecureSingleFreeDownload('${p.payment_url !== '#' ? p.payment_url : '#'}')">Download for Free</button>`;
        }

        syncWishlistBtnUI(p.id);

    } catch (e) {
        mainBlock.innerHTML = '<div class="loader-container"><p style="color:var(--text-muted)">Error loading product details. Please try again.</p></div>';
    }
}

// ==========================================
// WISHLIST LOGIC (COOKIES BASED)
// ==========================================
function getWishlistCookies() {
    const match = document.cookie.match(new RegExp('(^| )tempio_wishlist=([^;]+)'));
    if (match) {
        try {
            return JSON.parse(decodeURIComponent(match[2]));
        } catch (e) { }
    }
    return [];
}
function setWishlistCookies(arr) {
    document.cookie = "tempio_wishlist=" + encodeURIComponent(JSON.stringify(arr)) + "; path=/; max-age=31536000";
}
window.toggleWishlist = function (pid) {
    if (!localStorage.getItem('user_id')) {
        openAuthModal();
        return;
    }
    let list = getWishlistCookies();
    if (list.includes(pid)) {
        list = list.filter(id => id !== pid);
    } else {
        list.push(pid);
    }
    setWishlistCookies(list);
    syncWishlistBtnUI(pid);
    if (window.renderSettingsWishlist) window.renderSettingsWishlist();
};
function syncWishlistBtnUI(pid) {
    const btn = document.getElementById('btn-wishlist-' + pid);
    if (!btn) return;
    const list = getWishlistCookies();
    if (list.includes(pid)) {
        btn.innerHTML = '<svg width="24" height="24" viewBox="0 0 24 24" fill="#d9534f" stroke="#d9534f" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>';
        btn.style.background = 'rgba(217,83,79,0.1)';
        btn.style.transform = 'rotate(0deg) scale(1.1)';
    } else {
        btn.innerHTML = '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#666" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20.84 4.61a5.5 5.5 0 0 0-7.78 0L12 5.67l-1.06-1.06a5.5 5.5 0 0 0-7.78 7.78l1.06 1.06L12 21.23l7.78-7.78 1.06-1.06a5.5 5.5 0 0 0 0-7.78z"></path></svg>';
        btn.style.background = 'transparent';
        btn.style.transform = 'rotate(10deg)';
    }
}

// ==========================================
// PAYPAL SDK ENGINE
// ==========================================
function initPayPalButton(p) {
    const containerId = '#paypal-button-container';
    const containerEl = document.querySelector(containerId);

    if (!containerEl) return;
    containerEl.innerHTML = ''; // Clear stale buttons if re-opened

    paypal.Buttons({
        style: { shape: 'rect', color: 'blue', layout: 'vertical', label: 'checkout' },
        createOrder: function (data, actions) {
            // Pass dynamic Google Sheet price directly to PayPal
            return actions.order.create({
                purchase_units: [{ "amount": { "currency_code": "USD", "value": p.price.toString() } }]
            });
        },
        onApprove: function (data, actions) {
            return actions.order.capture().then(function (orderData) {
                // Beautiful Success UI feedback protecting the user
                containerEl.innerHTML = '<div style="padding: 16px; background: #22C55E; color: white; border-radius: 8px; text-align: center; font-weight: bold; font-size: 18px;">✅ Payment Successful! Redirecting you...</div>';

                // Fire Webhook to Python -> Apps Script to log the sale!
                fetch('/api/checkout-success', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ product_id: p.id, user_id: localStorage.getItem('user_id') })
                }).then(() => {
                    // Hand off the premium access file/URL via redirection
                    if (p.payment_url && p.payment_url !== '#') {
                        setTimeout(() => window.location.href = p.payment_url, 1500);
                    } else {
                        alert('Transaction Completed! Thank you ' + orderData.payer.name.given_name);
                    }
                }).catch(() => {
                    // Fallback redirect if internal counter sync fails
                    if (p.payment_url && p.payment_url !== '#') window.location.href = p.payment_url;
                });
            });
        },
        onError: function (err) {
            console.error('PayPal Checkout Process Failed', err);
        }
    }).render(containerId);
}

// ==========================================
// MULTI-ITEM CART CHECKOUT ENGINE
// ==========================================
function initCartPayPalButton(cartData) {
    const containerId = '#cart-paypal-container';
    const containerEl = document.querySelector(containerId);

    if (!containerEl) return;
    containerEl.innerHTML = '';

    if (!localStorage.getItem('user_id')) {
        containerEl.innerHTML = '<button class="btn btn-primary" style="width: 100%; font-size: 18px;" onclick="openAuthModal()">Login to Purchase</button>';
        return;
    }

    // Safety check for 100% free carts
    if (cartData.total === 0) {
        containerEl.innerHTML = '<button class="btn btn-primary" style="width: 100%; font-size: 18px;" onclick="processFreeCart()">Download Free Items</button>';
        return;
    }

    paypal.Buttons({
        style: { shape: 'rect', color: 'blue', layout: 'vertical', label: 'checkout' },
        createOrder: function (data, actions) {
            return actions.order.create({
                purchase_units: [{ "amount": { "currency_code": "USD", "value": cartData.total.toString() } }]
            });
        },
        onApprove: function (data, actions) {
            return actions.order.capture().then(function (orderData) {
                // Beautiful UI feedback
                containerEl.innerHTML = '<div style="padding: 16px; background: #22C55E; color: white; border-radius: 8px; text-align: center; font-weight: bold;">✅ Payment Processed! Generating your secure download links...</div>';

                // Collect IDs explicitly
                const productIds = cartData.items.map(item => item.product.id);

                // Fire payload sequence
                fetch('/api/cart-checkout-success', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ product_ids: productIds, user_id: localStorage.getItem('user_id') })
                }).then(res => res.json()).then((resData) => {
                    if (resData.success && resData.downloads) {
                        // Assemble UI delivery directly inside cart securely
                        let linksHtml = '<h3 style="margin-bottom: 12px; text-align: center; color: var(--color-primary);">Your Premium Downloads</h3>';
                        linksHtml += '<div style="display: flex; flex-direction: column; gap: 8px;">';
                        resData.downloads.forEach(d => {
                            linksHtml += `<a href="${d.url}" target="_blank" class="btn btn-secondary" style="font-size: 14px; text-decoration: none;">📄 Access ${d.title}</a>`;
                        });
                        linksHtml += '</div>';

                        // Gracefully replace cart contents with success modal
                        document.getElementById('cart-items').innerHTML = `<div style="padding: 24px; text-align: center;"><h2 style="font-size: 24px;">Thank you, ${orderData.payer.name.given_name}!</h2><p style="margin-top: 8px; margin-bottom: 24px; color: var(--text-muted); line-height: 1.5;">Your transaction was highly successful. Please access your secret files below:</p>${linksHtml}</div>`;

                        // Purge footer elements
                        const footer = document.querySelector('.cart-footer');
                        if (footer) footer.style.display = 'none';

                        // Refresh frontend cart metrics globally
                        fetchCart();
                    } else {
                        alert("Order secured, but we couldn't load the links instantly. Please check your email or contact support.");
                    }
                }).catch(console.error);
            });
        },
        onError: function (err) {
            console.error('PayPal Cart Checkout Failed', err);
        }
    }).render(containerId);
}

// Fallback trigger for fully $0 carts
window.processFreeCart = function () {
    const containerEl = document.querySelector('#cart-paypal-container');

    if (!localStorage.getItem('user_id')) {
        openAuthModal();
        return;
    }

    if (containerEl) containerEl.innerHTML = '<div style="padding: 16px; background: #22C55E; color: white; border-radius: 8px; text-align: center; font-weight: bold;">Generating links...</div>';

    // Pull cart state from backend sequentially
    fetch('/api/cart?t=' + Date.now())
        .then(r => r.json())
        .then(cartData => {
            if (!cartData || !cartData.items) return;
            const productIds = cartData.items.map(i => i.product.id);

            fetch('/api/cart-checkout-success', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ product_ids: productIds, user_id: localStorage.getItem('user_id') })
            }).then(r => r.json()).then(resData => {
                if (resData.success && resData.downloads) {
                    let linksHtml = '<h3 style="margin-bottom: 12px; text-align: center; color: var(--color-primary);">Your Downloads</h3>';
                    linksHtml += '<div style="display: flex; flex-direction: column; gap: 8px;">';
                    resData.downloads.forEach(d => {
                        linksHtml += `<a href="${d.url}" target="_blank" class="btn btn-secondary" style="font-size: 14px; text-decoration: none;">📄 Access ${d.title}</a>`;
                    });
                    linksHtml += '</div>';

                    document.getElementById('cart-items').innerHTML = `<div style="padding: 24px; text-align: center;"><h2 style="font-size: 24px;">Enjoy your free items!</h2><p style="margin-top: 8px; margin-bottom: 24px; color: var(--text-muted); line-height: 1.5;">Please securely access your files below:</p>${linksHtml}</div>`;

                    const footer = document.querySelector('.cart-footer');
                    if (footer) footer.style.display = 'none';
                    fetchCart();
                }
            }).catch(console.error);
        });
}

// ==========================================
// GOOGLE SHEETS REVIEW SYSTEM LOGIC
// ==========================================

// Tab switcher for unified review section
window.switchReviewTab = function(btn) {
    const tabId = btn.dataset.tab;
    // Deactivate all tabs and panels
    document.querySelectorAll('.reviews-tab-btn').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.reviews-tab-panel').forEach(p => p.classList.remove('active'));
    // Activate clicked tab and its panel
    btn.classList.add('active');
    const panel = document.getElementById(tabId);
    if (panel) panel.classList.add('active');
};

function generateStars(rating) {
    const r = Math.round(parseFloat(rating)) || 0;
    const filled = Math.max(0, Math.min(5, r));
    const empty = 5 - filled;
    // Use \u2605 (filled star) and \u2606 (hollow star)
    return `<span style="color:#C8A84B;">${'\u2605'.repeat(filled)}</span>` +
        `<span style="color:rgba(65,67,27,0.35);">${'\u2606'.repeat(empty)}</span>`;
}

window.fetchAndRenderReviews = async function (productId) {
    try {
        const res = await fetch(`/api/reviews/${productId}?t=${Date.now()}`);
        const reviews = await res.json();
        const listEl = document.getElementById('reviews-list-container');

        if (!reviews || reviews.length === 0) {
            listEl.innerHTML = '<div class="reviews-empty">No reviews yet. Be the first to share your experience!</div>';
            document.getElementById('dynamic-star-average').innerHTML = '';
            return;
        }

        let totalStars = 0;
        listEl.innerHTML = reviews.map(r => {
            totalStars += r.rating;
            const d = new Date(r.date);
            const dateStr = !isNaN(d) ? d.toLocaleDateString() : '';
            const commentHtml = r.comment.trim() ? `<p class="review-comment">${r.comment}</p>` : ``;

            return `
              <div class="review-item">
                <div class="review-item-header">
                  <div>
                    <div class="review-author">${r.name}</div>
                    <div class="review-stars">${generateStars(r.rating)}</div>
                  </div>
                  <div class="review-date">${dateStr}</div>
                </div>
                ${commentHtml}
              </div>`;
        }).join('');

        document.getElementById('review-count-badge').textContent = `(${reviews.length})`;

        // Re-calculate math average perfectly client-side!
        const avg = (totalStars / reviews.length).toFixed(1);
        document.getElementById('dynamic-star-average').innerHTML = `★ ${avg} <span class="avg-label">Average</span>`;
    } catch (e) {
        console.error('Failed to load reviews', e);
    }
}

window.submitReview = function (e, productId) {
    e.preventDefault();
    const btn = document.getElementById('submit-rev-btn');
    const msg = document.getElementById('rev-msg');

    if (!localStorage.getItem('user_id')) {
        openAuthModal();
        return;
    }

    const payload = {
        product_id: productId,
        name: localStorage.getItem('username') || 'Guest',
        rating: parseInt(document.getElementById('rev-rating').value),
        comment: document.getElementById('rev-comment').value
    };

    btn.textContent = 'Submitting...';
    btn.disabled = true;
    msg.textContent = '';

    fetch('/api/submit-review', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
    }).then(r => r.json()).then(data => {
        if (data.success) {
            msg.style.color = 'var(--clr-mid)';
            msg.textContent = '\u2713 Review submitted successfully!';
            document.getElementById('submit-review-form').reset();

            // Reset the star picker UI back to 5 stars after form reset
            const starPicks = document.querySelectorAll('.star-pick');
            const ratingInput = document.getElementById('rev-rating');
            if (starPicks.length && ratingInput) {
                ratingInput.value = 5;
                starPicks.forEach(s => { s.style.color = '#C8A84B'; });
            }

            fetchAndRenderReviews(productId); // Reload feed instantly
        } else {
            msg.style.color = 'red';
            msg.textContent = 'Failed to submit review.';
        }
    }).catch(() => {
        msg.style.color = 'red';
        msg.textContent = 'Error connecting to server.';
    }).finally(() => {
        btn.textContent = 'Submit Review';
        btn.disabled = false;
    });
}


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

    // Close by clicking outside container inner content or empty empty-state
    searchOverlay.addEventListener('click', (e) => {
        if (e.target === searchOverlay ||
            e.target.classList.contains('container') ||
            e.target.classList.contains('search-results-wrapper') ||
            e.target.classList.contains('search-results-grid') ||
            e.target.classList.contains('search-empty-state')) {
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
                filtered = filtered.filter(p => p.rating >= 4.0).sort((a, b) => b.rating - a.rating);
            } else if (wantsPopular) {
                filtered = filtered.sort((a, b) => b.sales - a.sales);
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


// ==========================================
// USER AUTHENTICATION & SESSIONS
// ==========================================
function openAuthModal() {
    const overlay = document.getElementById('auth-overlay');
    if (overlay) overlay.classList.add('open');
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
            if (userDropdown && userDropdown.classList.contains('open')) {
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
                    headers: { 'Content-Type': 'application/json' },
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
                    headers: { 'Content-Type': 'application/json' },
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

    grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 40px; color: var(--text-muted);">Loading your orders please wait.....</div>';

    try {
        const [ordersRes, products] = await Promise.all([
            fetch('/api/orders/' + userId).then(r => r.json()),
            fetchAndCacheProducts()
        ]);

        if (!ordersRes || ordersRes.length === 0) {
            grid.innerHTML = '<div style="grid-column: 1/-1; text-align: center; padding: 40px; color: var(--text-muted); font-size: 18px;">You haven\'t purchased any templates yet. <br><br> <a href="shop.html" class="btn btn-primary">Browse Shop</a></div>';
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

window.handleSecureSingleFreeDownload = function (url) {
    if (!localStorage.getItem('user_id')) {
        openAuthModal();
    } else {
        if (url !== '#') window.open(url, '_blank');
        else alert('File unavailable.');
    }
};

// ==========================================
// MOBILE FILTER DRAWER
// ==========================================
window.openFilterDrawer = function() {
    const sidebar = document.getElementById('shop-sidebar');
    const overlay = document.querySelector('.filter-overlay');
    if (sidebar) sidebar.classList.add('filter-open');
    if (overlay) overlay.classList.add('active');
    document.body.classList.add('filter-panel-open');
};

window.closeFilterDrawer = function() {
    const sidebar = document.getElementById('shop-sidebar');
    const overlay = document.querySelector('.filter-overlay');
    if (sidebar) sidebar.classList.remove('filter-open');
    if (overlay) overlay.classList.remove('active');
    document.body.classList.remove('filter-panel-open');
};
