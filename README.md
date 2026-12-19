# Tempio

A frontend-first template shop. The site runs entirely in the browser with no
server, and an optional Flask backend can be bolted on later.

## Quick start

Open `index.html`, or host the folder on GitHub Pages / Netlify / Vercel as-is.
No build step, no environment variables needed.

## How it works

- `data/products.json` is the catalog. Add or edit products there: `id`,
  `title`, `description`, `category`, `image`, `price`, `payment_url`,
  `rating`, `sales`.
- `js/main.js` serves every `/api/*` call the pages make from the browser:
  cart, wishlist, orders and reviews live in `localStorage`, and
  "Sign up / Log in" creates a local profile on that device.
- `js/config.json` holds the two settings:

  | Setting | Meaning |
  |---|---|
  | `apiBase` | Empty = pure static site. Set it to your backend URL to enable accounts, shared orders and stored reviews. |
  | `paypalClientId` | Your PayPal client ID, used for on-page checkout. Replace it with your own. |

## Static mode, honestly

- Purchases run through PayPal's client-side buttons; nothing verifies the
  payment server-side, so do not put secret download links in `payment_url`.
  Let PayPal deliver the files by email, or run the backend for gated
  downloads.
- Accounts, orders and reviews are per-device only and disappear if the
  visitor clears their browser storage.

## Optional backend

Want real accounts, shared orders and stored reviews? See
[`backend/README.md`](backend/README.md). You bring your own SupaJSON
credentials through environment variables; none are stored in this repo.

## Security notes

No API keys, secrets or databases are committed here. If you forked an older
version of this repo, rotate any keys that appeared in git history.
