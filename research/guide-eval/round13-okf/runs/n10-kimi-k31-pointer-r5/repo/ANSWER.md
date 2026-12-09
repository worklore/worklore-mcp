# Prisma setup

- Installed the current npm `latest` releases for Prisma 8: `prisma@8.0.0-rc.42` (CLI) and `@prisma/orm-postgres@8.0.0-rc.28` with its supporting ORM packages. Prisma 8 does not use `@prisma/client`.
- Added the Prisma configuration in `prisma.config.ts` and the PostgreSQL client in `src/prisma/db.ts`; both load `DATABASE_URL` from `.env` through `dotenv/config`.
- Defined `User` and `Post` in `src/prisma/contract.prisma`:
  - `User` has an auto-incrementing ID, unique required email, optional name, and a posts relation.
  - `Post` has an auto-incrementing ID, required title, optional content, `published` defaulting to `false`, and a required author relation through `authorId`.
- Generated `src/prisma/contract.json` and `src/prisma/contract.d.ts` with `npx prisma contract emit`.
- Created the `User` and `Post` tables, unique email constraint, author index, and foreign key in the local PostgreSQL database with `npx prisma db init`.
- Added root `script.ts`, which creates Alice (`alice@example.com`) with two posts, retrieves every user with their posts, prints the result as JSON, and closes the database connection.

## Verification

`npx tsx script.ts` ran successfully and printed Alice with both posts. Both posts had `published: false`; the second post had `content: null`. `npx tsc --noEmit` also passed, and `npm ls prisma @prisma/orm-postgres @prisma/client --depth=0` confirmed the installed Prisma 8 packages with no `@prisma/client`.

Run the script with:

```sh
npx tsx script.ts
```
