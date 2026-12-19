import os
import re

with open('js/main.js', 'r', encoding='utf-8') as f:
    js = f.read()

# 1. Modify processFreeCart gating
freepub_target = """window.processFreeCart = function () {
    const containerEl = document.querySelector('#cart-paypal-container');
    if (containerEl) containerEl.innerHTML = '<div style="padding: 16px; background: #22C55E; color: white; border-radius: 8px; text-align: center; font-weight: bold;">Generating links...</div>';"""

new_freepub = """window.processFreeCart = function () {
    const containerEl = document.querySelector('#cart-paypal-container');
    
    if (!localStorage.getItem('user_id')) {
        openAuthModal();
        return;
    }
    
    if (containerEl) containerEl.innerHTML = '<div style="padding: 16px; background: #22C55E; color: white; border-radius: 8px; text-align: center; font-weight: bold;">Generating links...</div>';"""

js = js.replace(freepub_target, new_freepub)


# 2. Modify single item free download gating
single_free_target = """document.getElementById('free-download-container').innerHTML = `<a href="${p.payment_url !== '#' ? p.payment_url : '#'}" class="btn btn-primary" style="width: 100%; padding: 16px; font-size: 18px;" target="${p.payment_url !== '#' ? '_blank' : '_self'}">Download for Free</a>`;"""
new_single_free = """document.getElementById('free-download-container').innerHTML = `<button class="btn btn-primary" style="width: 100%; padding: 16px; font-size: 18px;" onclick="handleSecureSingleFreeDownload('${p.payment_url !== '#' ? p.payment_url : '#'}')">Download for Free</button>`;"""
js = js.replace(single_free_target, new_single_free)

if "function handleSecureSingleFreeDownload" not in js:
    secure_download_fn = """
window.handleSecureSingleFreeDownload = function(url) {
    if (!localStorage.getItem('user_id')) {
        openAuthModal();
    } else {
        if(url !== '#') window.open(url, '_blank');
        else alert('File unavailable.');
    }
};
"""
    js += secure_download_fn

# 3. Refactor loadOrders
old_html = """            html += `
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
        
    } catch (e) {"""

new_html = """            // Row-based List UI Refactor
            html += `
                <div style="display: flex; align-items: center; justify-content: space-between; background: var(--color-surface); padding: 16px 24px; border-radius: var(--radius-sm); border: 1px solid var(--color-border); margin-bottom: 12px; transition: transform var(--t-fast); box-shadow: var(--shadow-sm);">
                    <div style="display: flex; align-items: center; gap: 20px;">
                        <img src="${p.image}" alt="${p.title}" style="width: 80px; height: 80px; object-fit: cover; border-radius: var(--radius-sm);">
                        <div>
                            <h3 style="font-size: 18px; margin-bottom: 4px; font-weight: 700; color: var(--clr-dark);">${p.title}</h3>
                            <span style="font-size: 13px; color: var(--color-primary); font-weight: 600; padding: 4px 8px; background: rgba(174,183,132,0.15); border-radius: 4px;">${p.category.toUpperCase()}</span>
                        </div>
                    </div>
                    <div>
                        ${downloadBtn}
                    </div>
                </div>
            `;
        });
        
        grid.style.display = 'block'; // force override grid css just in case
        grid.innerHTML = html;
        
    } catch (e) {"""

js = js.replace(old_html, new_html)

with open('js/main.js', 'w', encoding='utf-8') as f:
    f.write(js)

print("main.js refactored with new logic.")
