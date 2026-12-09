# Prisma setup

## Version
- Installed **Prisma 7.10.1** (`prisma` dev dep, `@prisma/client`, `@prisma/adapter-pg`), plus `dotenv`.
- Note: on npm, `prisma`'s `latest` dist-tag currently points to `8.0.0-rc.42` (a release
  candidate published 2026-12-08), but there is no `@prisma/client` or `@prisma/adapter-pg`
  at that version — their `latest` is 7.10.1. CLI and client must match, so I used the
  current stable release, 7.10.1, for all Prisma packages.

## Files
- `prisma/schema.prisma` — `prisma-client` generator (output `src/generated/prisma`), PostgreSQL datasource.
  - `User`: `id` (autoincrement), `email` (unique), `name` (optional), `posts`.
  - `Post`: `id`, `title`, `content` (optional), `published` (default `false`), `author` relation via `authorId` (required → exactly one author).
- `prisma.config.ts` — Prisma 7 config; reads `DATABASE_URL` from `.env` (no URL in the schema).
- `prisma/migrations/<timestamp>_init/migration.sql` — initial migration.
- `script.ts` — connects via the `@prisma/adapter-pg` driver adapter (required in Prisma 7), creates a user with two posts
  (one published, one draft), then prints all users with their posts. The email has a timestamp suffix so the script can
  be run repeatedly without hitting the unique constraint.
- `package.json` — added `postinstall: prisma generate` (generated client is gitignored), `db:migrate`, `script`.
- `.gitignore` — added `src/generated`.

## Database
Ran `npx prisma migrate dev --name init` against the local DB in `.env`; it created the `User`, `Post`
(and `_prisma_migrations`) tables.

## Verification
- `npx tsx script.ts` — ran successfully and printed the user with both posts.
- `npx tsc --noEmit` — passes.

## Notes
- npm skipped dependency install scripts (prisma preinstall, esbuild postinstall) per its install-scripts policy; everything
  worked without them.
- `src/index.ts` (in-memory store) was left unchanged.
