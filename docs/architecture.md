# Architecture

```mermaid
flowchart TD
    A[Synthetic CRM and billing data] --> B[SQLite staging]
    B --> C[SQL quality rules]
    B --> D[Reconciliation checks]
    B --> E[AI label evaluation]
    C --> F[Quality issue register]
    D --> F
    E --> G[Human review queue]
    G --> H[Corrected training labels]
    F --> I[Evidence report]
    G --> I
```

The generator writes CSV files incrementally, and the loader inserts them in bounded batches. This keeps memory use stable as the requested dataset size grows. SQLite makes the demonstration portable while preserving explicit SQL transformations, joins, reconciliation and indexes. The storage module can later be replaced with DuckDB or PostgreSQL without changing review policy.

