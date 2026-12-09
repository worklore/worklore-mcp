# Prisma setup

- Checked npm's current tags: `prisma@latest` is **8.0.0-rc.42** and `@prisma/orm-postgres@latest` is **8.0.0-rc.28**. Installed those releases with a lockfile. Prisma 8 uses `@prisma/orm-postgres`; the separate `@prisma/client` package is still on version 7 and is not used here.
- Added `prisma.config.ts`, the database client in `src/prisma/db.ts`, and the schema in `src/prisma/contract.prisma`, together with generated JSON and TypeScript contracts. Configuration loads the existing `.env` and targets the local PostgreSQL 17 server.
- Defined `User` with an automatic integer primary key, required unique email, optional name, and posts. Defined `Post` with an automatic integer primary key, required title, optional content, `published` defaulting to `false`, and a required author foreign key.
- Ran `npx prisma contract emit` and `npx prisma db init` against the existing local database. Both tables, the email uniqueness constraint, and the author foreign key now exist. Prisma's database reference and contract snapshot are in `migrations/`.
- Added `script.ts`. Each run atomically creates one user and two posts, then prints every user with their posts as formatted JSON. A UUID in the example email allows repeated runs. The database connection closes on success or failure.

Run the example from the project root:

```sh
npx tsx script.ts
```

Verified the script against the local database: it printed the created user with both posts, each with `published: false`; the omitted content was `null`. Also verified the actual database column defaults, nullability, primary keys, unique email constraint, and author foreign key. `npx tsc --noEmit` passes.

For future schema edits, regenerate with `npm run contract:emit`. The generated `prisma-8.md` describes the Prisma 8 workflow.
