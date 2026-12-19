# Stock transfers

Transfers follow `requested → approved → dispatched → received`. Requested and approved transfers may be cancelled.

Dispatch locks source balances, verifies available stock, reduces source on-hand quantities, and records transfer-out movements atomically. Receiving locks or creates destination balances, adds the transferred quantities, and records transfer-in movements atomically. The transfer record tracks quantities while in transit.

A transfer cannot be dispatched twice or received before dispatch. Product balances are processed in ascending product ID order to reduce deadlock risk.
