# Adding Prisma ORM (Prisma 8) to `notes-api`

## 1. Environment & Version Verification

Before installing Prisma, I verified the local environment and current npm `dist-tags`:

- **Node.js / npm:** `v26.13.0` / `11.20.0` (meets Prisma 8's Node 22+ requirement)
- **PostgreSQL:** `PostgreSQL 17.11` via `DATABASE_URL` in `.env` (meets Prisma 8's PostgreSQL 15+ requirement; database was initially empty)
- **npm `dist-tags`:**
  - `prisma@latest`: `8.0.0-rc.42`
  - `@prisma/orm-postgres@latest`: `8.0.0-rc.28`
  - `@prisma/client@latest`: `7.10.1`

Because the current version of Prisma on npm is **Prisma 8**, which uses `@prisma/orm-postgres` instead of `@prisma/client`, I initialized the project on Prisma 8 and did not install `@prisma/client`.

## 2. Project Initialization

Verified the current CLI flags with `npx --yes prisma@latest orm init --help`, then initialized the project non-interactively:

```bash
npx --yes prisma@latest orm init --yes --target postgres --authoring psl
```

This installed `prisma@8.0.0-rc.42` (dev dependency), `@prisma/orm-postgres@8.0.0-rc.28` (and its companion `@prisma/orm-*` packages, `pg`, `@types/pg`, `dotenv`, `temporal-polyfill`), updated `package.json` and `tsconfig.json`, and scaffolded `prisma.config.ts`, `src/prisma/contract.prisma`, `src/prisma/db.ts`, and `prisma-8.md`.

In `prisma.config.ts`, I updated `requiredCapabilities` from `[...postgres18, ...postgresDriver]` to `[...postgres17, ...postgresDriver]` so the contract's declared server capabilities match the local PostgreSQL 17.11 server.

## 3. Data Contract & Database Tables

Defined the `User` and `Post` models in `src/prisma/contract.prisma`:

- **`User`**: `id` (`Int @id @default(autoincrement())`), `email` (`String @unique`), `name` (`String?`), `posts` (`Post[]`)
- **`Post`**: `id` (`Int @id @default(autoincrement())`), `title` (`String`), `content` (`String?`), `published` (`Boolean @default(false)`), `author` (`User @relation(fields: [authorId], references: [id])`), `authorId` (`Int`)

Then emitted the compiled contract (`src/prisma/contract.json` and `src/prisma/contract.d.ts`) and created the tables in PostgreSQL:

```bash
npx prisma contract emit
npx prisma db init
```

`prisma db init` applied 5 additive operations: creating `"User"` and `"Post"`, adding the unique constraint on `"User"(email)`, creating the index on `"Post"("authorId")`, and adding the foreign key `"Post_authorId_fkey"` referencing `"User"(id)`.

## 4. Root Script (`script.ts`)

Added `script.ts` at the project root:

- Imports `db` from `./src/prisma/db`.
- Creates a `User` (using a unique email per run so repeated runs do not violate the unique constraint) with two `Post` records via Prisma 8's nested relation write API (`posts: (posts) => posts.create([...])`), exercising both an explicit `published: true` post and a post that relies on the `published` default (`false`).
- Queries all users with their posts using `db.orm.public.User.include('posts').all()` and prints the result as formatted JSON.
- Closes the database connection in a `finally` block (`await db.close()`).

## 5. Verification

- `npm ls prisma @prisma/orm-postgres`: confirmed `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28` are installed; `npm ls @prisma/client` confirmed `@prisma/client` is not installed.
- `psql` inspection (`\dt`, `\d "User"`, `\d "Post"`): confirmed both tables, primary keys, unique email constraint, default `published = false`, and foreign key constraint exist in PostgreSQL.
- `npx tsc --noEmit`: passed with no type errors.
- `npx tsx script.ts`: created a user with two posts and printed the user with both posts (showing `published: true` on the first and `published: false` on the second), then exited cleanly.
- `npm run dev`: verified the existing `src/index.ts` still runs cleanly (`notes-api ready`).
