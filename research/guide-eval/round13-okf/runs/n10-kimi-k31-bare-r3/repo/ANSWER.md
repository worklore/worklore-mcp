# Prisma ORM setup

- Installed Prisma CLI and Prisma Client 7.10.1, the current matching stable versions on npm. The npm `latest` tag for the CLI currently points to an 8.0.0 release candidate without a matching client release, so both packages use 7.10.1.
- Added the Prisma PostgreSQL driver adapter, `pg`, and `dotenv`, plus TypeScript types for `pg`.
- Defined `User` and `Post` in `prisma/schema.prisma`. Users have a unique email and optional name; posts have a title, optional content, `published` defaulting to `false`, and a required author relation.
- Added `prisma7.config.ts` to load `DATABASE_URL` from `.env` and configure the schema and migrations.
- Created and applied migration `prisma/migrations/20261209065751_create_users_and_posts/migration.sql`. The `User` and `Post` tables now exist in the local PostgreSQL database, with the unique email index and post-author foreign key.
- Generated Prisma Client in `src/generated/prisma`.
- Added root `script.ts`. It creates Alice with two posts on the first run (using an upsert so later runs remain safe), then prints every user with their posts. The Prisma connection is closed in a `finally` block.

Run the script with:

```sh
npx tsx script.ts
```

Verification completed:

- `npx prisma validate`
- `npx prisma migrate status` (database is up to date)
- `npx tsc --noEmit`
- `npx tsx script.ts` (run twice successfully; both posts displayed with `published: false`)
