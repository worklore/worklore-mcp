# Prisma ORM setup

Installed the current npm `latest` Prisma CLI, **8.0.0-rc.42**, and the current PostgreSQL ORM package, **@prisma/orm-postgres 8.0.0-rc.28**. These packages have different release versions; Prisma 8 uses `@prisma/orm-postgres` rather than the older `@prisma/client`. Added dependencies and a lockfile.

Configured Prisma and the database client to load the existing local PostgreSQL `DATABASE_URL` from `.env`. The connection settings were preserved.

Defined models in `src/prisma/contract.prisma`:

- `User`: auto-incrementing ID, required unique email, optional name, and posts.
- `Post`: auto-incrementing ID, required title, optional content, published defaulting to false, and a required author foreign key.

Generated `contract.json` and `contract.d.ts` with `npx prisma contract emit`, then ran `npx prisma db init` to create the tables, constraints, and author index in the local database. Prisma's database initialization snapshots are under `migrations/`.

Added `script.ts`. Run it from the project root:

```sh
npx tsx script.ts
```

Each run creates a user with a fresh unique email and two posts in a transaction, then prints every user with their posts as JSON. One post explicitly sets published to true; the other omits published and content to demonstrate the false default and optional content. The script closes the database connection and exits unsuccessfully if an operation fails. Repeated runs add another user and two posts.

Verification completed:

- `npx tsc --noEmit` passed.
- `npx tsx script.ts` passed and printed the created user with both posts; the draft had `published: false` and `content: null`.
- Direct PostgreSQL catalog queries confirmed both tables, nullable name/content, the false database default, unique email, and the required author foreign key.

No deployment, publishing, submission, or external reporting was performed.
