# StockGuard frontend

React + Vite interface for the StockGuard inventory operations API.

## Run locally

Requires Node.js 20+ and the backend running at http://127.0.0.1:8000.

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

Open http://localhost:5173. Set VITE_API_BASE_URL in .env when the API is hosted elsewhere.

## Screens and workflows

- Sign-in, token persistence and current-session validation
- Operational overview and low-stock attention
- Product catalogue, warehouse and supplier management
- Inventory balances, adjustments, issues, reservations, releases and movement history
- Multi-line purchase orders, submit, receive remaining quantities and cancel
- Multi-line warehouse transfers, approve, dispatch, receive and cancel
- Business-admin team creation and role assignment
- Responsive navigation, search, refresh, forms, error/loading/empty states

The interface uses the existing API as its source of truth. Operations not exposed by the current backend (supplier reactivation, user editing/deactivation and per-warehouse user permissions) are intentionally not simulated in the UI.
