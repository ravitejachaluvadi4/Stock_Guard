# StockGuard frontend

Requires Node.js 20 or newer.

Windows PowerShell setup:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

The app runs at http://localhost:5173 and uses the API at http://127.0.0.1:8000/api/v1 by default.

Build for production with `npm run build`. The interface uses a restrained light palette, navy navigation, compact tables, subtle borders and responsive layouts. It currently provides sign-in and live read views for dashboard, products, inventory, warehouses, suppliers, purchase orders and transfers. Further write workflows will be connected in subsequent UI milestones.
