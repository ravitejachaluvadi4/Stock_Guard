# Domain modules

Each domain owns its persistence models, validation schemas, service operations and API router. API routers are assembled centrally in `app/api/router.py`. Services own business rules and transaction boundaries; routers translate expected domain errors into HTTP responses.
