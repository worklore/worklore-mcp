# Prisma ORM setup

- Installed Prisma ORM 7.10.1 (`prisma` and `@prisma/client`), the current stable client version on npm, with matching CLI and PostgreSQL adapter versions. Also installed `pg` and `dotenv`.
- Added `prisma.config.ts` to load `DATABASE_URL` from `.env` and configure the schema and migrations.
- Defined `User` and `Post` in `prisma/schema.prisma`:
  - Users have an auto-incrementing ID, a unique required email, an optional name, and any number of posts.
  - Posts have an auto-incrementing ID, a required title, optional content, `published` defaulting to `false`, and a required author relation.
- Created and applied `prisma/migrations/20261209040619_init/migration.sql` to the local PostgreSQL database. This created both tables, the unique email index, and the post-author foreign key.
- Generated Prisma Client into `generated/prisma` and added that generated directory to `.gitignore`.
- Added `script.ts`, which creates Alice with two posts on its first run (using an upsert so later runs also succeed), then fetches and prints every user with their posts included.

## Verification

- `npx prisma migrate dev --name init` applied the migration successfully.
- `npx prisma generate` generated the client successfully.
- `npx tsx script.ts` ran successfully and printed Alice with both posts; both posts had `published: false`.
- `npx tsc --noEmit` completed without TypeScript errors.
