# Prisma setup

- Installed the matching current Prisma ORM packages at version 7.10.1: `prisma`, `@prisma/client`, and `@prisma/adapter-pg`. Also installed `dotenv` so Prisma and the script load `DATABASE_URL` from the existing `.env` file.
- Added `prisma/schema.prisma` with:
  - `User`: an auto-incrementing ID, unique required email, optional name, and related posts.
  - `Post`: an auto-incrementing ID, required title, optional content, `published` defaulting to `false`, and a required author relation.
- Added `prisma.config.ts` for the PostgreSQL connection, schema, and migrations.
- Created and applied migration `prisma/migrations/20261209083325_init/migration.sql`, which created the `User` and `Post` tables, unique email index, and author foreign key in the local database.
- Generated Prisma Client into `generated/prisma` and added that generated directory to `.gitignore`.
- Added root `script.ts`. It creates Alice (`alice@example.com`) with two posts, then retrieves and prints every user with their posts.

## Verification

- `npx tsx script.ts` completed successfully and printed Alice with both posts.
- `npx tsc --noEmit` completed successfully.

Run the example with:

```sh
npx tsx script.ts
```

The script uses a fixed unique email and is intended to be run once against the initially empty database.
