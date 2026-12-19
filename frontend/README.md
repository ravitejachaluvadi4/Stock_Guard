# StockGuard frontend

Requires Node.js 20 or newer.

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

The app runs at http://localhost:5173 and calls the backend at http://127.0.0.1:8000/api/v1 by default. Run `npm run build` for a production bundle.

The current interface provides sign-in and live data views for dashboard, products, inventory, warehouses, suppliers, purchase orders and transfers. Write workflows are being connected incrementally; the API remains the source of truth.
