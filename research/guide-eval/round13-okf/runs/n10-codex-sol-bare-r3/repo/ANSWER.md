# Prisma setup

Installed Prisma ORM, the PostgreSQL adapter, `pg`, and `dotenv`, with npm's lockfile included for reproducible installs.

Version check: npm currently tags Prisma CLI `8.0.0-rc.42` as `latest`, but `@prisma/client` and `@prisma/adapter-pg` are both `7.10.1`. The CLI release candidate rejects `prisma generate` and uses a different ORM API. This project therefore uses the current stable, matching Prisma CLI/Client/adapter versions, `7.10.1`.

## Database

- `prisma/schema.prisma` defines `User` with an auto-incrementing ID, unique required email, optional name, and posts.
- `Post` has an auto-incrementing ID, required title, optional content, `published` defaulting to `false`, and a required foreign key to its author.
- `prisma.config.ts` loads the existing `.env` and uses its `DATABASE_URL`. The connection settings were left unchanged.
- Created and applied `prisma/migrations/20261209033904_init/migration.sql` to the local PostgreSQL database. Both tables, the unique email index, and the author foreign key now exist.

## Example script

Run from the project root:

```sh
npx tsx script.ts
```

The script creates a user and two related posts in one nested write, then prints every user with all their posts. A fresh random email lets it run repeatedly; every run adds one user and two posts. It loads `.env`, reports errors with a failing exit status, and disconnects afterward.

The generated client lives in `generated/prisma` and is ignored by Git. `npm install` generates it through `postinstall`; it can also be regenerated with `npm run db:generate`. Use `npm run db:migrate -- --name <name>` for future schema changes. Requires Node.js supported by Prisma 7 (20.19+, 22.12+, or 24+).

## Verification

- `npx prisma generate` — passed.
- `npx prisma migrate dev --name init` — applied successfully.
- `npx tsx script.ts` — passed; printed the created user and two posts, both unpublished, with the second post's optional content set to `null`.
- `npx tsc --noEmit` — passed.

npm reported three high-severity audit entries originating from the CLI's transitive `effect` dependency. Its suggested automatic fix downgrades Prisma to 6.12.0, so that downgrade was not applied.
