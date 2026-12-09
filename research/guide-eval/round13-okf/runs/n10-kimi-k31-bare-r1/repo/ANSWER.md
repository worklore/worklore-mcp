# Prisma setup

- Installed Prisma ORM 7.10.1 (`prisma` and `@prisma/client`), the current stable client version from npm, with matching CLI/client versions.
- Added the PostgreSQL driver adapter (`@prisma/adapter-pg` and `pg`) and `dotenv` for loading `DATABASE_URL` from the existing `.env` file.
- Added `prisma/schema.prisma` with:
  - `User`: an auto-incrementing ID, unique required email, optional name, and related posts.
  - `Post`: an auto-incrementing ID, required title, optional content, `published` defaulting to `false`, and a required author relation to one user.
- Added `prisma.config.ts` and generated the TypeScript Prisma Client in `src/generated/prisma`.
- Created and applied `prisma/migrations/20261209032842_init/migration.sql`; the `User` and `Post` tables now exist in the local PostgreSQL database.
- Added root `script.ts`. On its first run it creates Alice with two posts, then retrieves and prints every user with their posts. It uses an upsert so rerunning it does not fail on Alice's unique email.

Run the script with:

```sh
npx tsx script.ts
```

Verified successfully with `npx tsx script.ts` and `npx tsc --noEmit`.
