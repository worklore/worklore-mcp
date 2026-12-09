# Prisma ORM setup

- Checked npm's current distribution tags and installed the Prisma 8 line: `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28`. Prisma 8 uses `@prisma/orm-postgres` for PostgreSQL rather than the older `@prisma/client` package.
- Ran Prisma's PostgreSQL initializer, which added `prisma.config.ts`, `src/prisma/db.ts`, `prisma-8.md`, supporting dependencies, and the data contract scaffold. The existing `.env` supplies `DATABASE_URL`.
- Defined `User` and `Post` in `src/prisma/contract.prisma`:
  - `User` has an auto-incrementing ID, unique email, optional name, and a one-to-many `posts` relation.
  - `Post` has an auto-incrementing ID, required title, optional content, `published` defaulting to `false`, and a required author relation through `authorId`.
- Ran `npx prisma contract emit` to generate `src/prisma/contract.json` and `src/prisma/contract.d.ts`.
- Ran `npx prisma db init` against the local PostgreSQL database. It created the `User` and `Post` tables, the unique email constraint, the author index, and the foreign key.
- Added root-level `script.ts`. It creates a user and two posts, retrieves every user with `include('posts')`, prints the result as formatted JSON, and closes the database connection. A UUID in each generated email keeps repeated runs from violating the unique constraint.

## Verification

- `npx tsx script.ts` completed successfully and printed each user with both associated posts. Both posts showed `published: false`; the second post showed `content: null`.
- `npx tsc --noEmit` completed successfully.

Run the example with:

```sh
npx tsx script.ts
```
