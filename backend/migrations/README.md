# Migrations

Plain SQL, applied in numeric order. There is no ORM and no migration framework —
this is deliberate: the schema stays readable and an AI agent can extend it safely.

## Apply them

Run each file in order against your database (host-side example):

```bash
for f in migrations/0*.sql; do
  sudo -u postgres psql -d YOUR_DB -f "$f"
done
```

## Grant the app user access to NEW tables

The app connects as a non-superuser. After adding a table, grant it:

```bash
sudo -u postgres psql -d YOUR_DB -c \
  "GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO YOUR_APP_USER;"
sudo -u postgres psql -d YOUR_DB -c \
  "GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO YOUR_APP_USER;"
```

## Add a migration

Create the next numbered file (e.g. `006_add_xyz.sql`), keep it idempotent
(`IF NOT EXISTS`), apply it, then document the change in `DATABASE.md`.

## Seed an admin (optional)

```sql
UPDATE users SET role = 'admin' WHERE email = 'you@example.com';
```
