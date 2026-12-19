# Users and access control

Business administrators can create users and assign one of the supported roles: business admin, warehouse manager, warehouse staff, or inventory manager. User passwords are hashed before persistence and are never returned by API responses.

The current role checks are enforced by API dependencies. Warehouse-specific user assignment and scoped warehouse permissions remain a follow-on access-control task; the current role model is global rather than warehouse-scoped.
