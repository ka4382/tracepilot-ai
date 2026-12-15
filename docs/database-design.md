# Database design

| Table | Identity and constraints | Contents |
|---|---|---|
| incidents | id primary key, created index | Description, affected service and immutable observations |
| investigations | id primary key, incident_id unique foreign key, status index | Version, status, JSON checkpoint, timestamps |
| events | (run_id, seq) composite primary key | Append-only step, time and public decision summary |
| knowledge_vectors | versioned document section primary key | Kind and 192-dimensional pgvector embedding in the full profile |

Alembic v001 creates the schema or adopts the compatible original three-table prototype. Use `python -m alembic upgrade head` for an explicit migration. The API applies migrations on startup. A single API coordinator is supported. Experiments using multiple API replicas should move migrations to a dedicated release job.

A version-checked update plus event insert form one transaction. A 90-second lease lets a five-second sweeper reclaim an interrupted worker. Tool reads may repeat across a crash boundary. Reports resolving old citations use the immutable run snapshot.
