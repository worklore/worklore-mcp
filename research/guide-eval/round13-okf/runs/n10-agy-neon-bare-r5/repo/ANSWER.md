# Prisma ORM Setup Summary

## 1. Checked current Prisma version on npm and initialized Prisma 8

- Checked `npm view prisma dist-tags` and `npm view @prisma/client dist-tags`:
  - `prisma@latest` is `8.0.0-rc.42` (Prisma 8).
  - `@prisma/client@latest` is still `7.10.1` because Prisma 8 replaces `@prisma/client` with `@prisma/orm-postgres` (so `@prisma/client` was not installed).
- Installed existing dependencies (`npm install`) and initialized Prisma 8 for PostgreSQL with PSL authoring:
  ```bash
  npx -y prisma@latest orm init --yes --target postgres --authoring psl
  ```
- Installed packages:
  - `prisma@8.0.0-rc.42` (devDependency)
  - `@prisma/orm-postgres@8.0.0-rc.28` and companion `@prisma/orm-*` 8.x runtime/toolchain packages, `pg`, `@types/pg`, `dotenv`, and `temporal-polyfill`
- Generated files: `prisma.config.ts`, `src/prisma/contract.prisma`, `src/prisma/db.ts`, `prisma-8.md`, and updated `package.json`, `tsconfig.json`, `.gitignore`, `.gitattributes`, `.env.example`.

## 2. Modeled `User` and `Post` and emitted the data contract

- Updated `src/prisma/contract.prisma` with the `User` and `Post` models:
  - `User`: `id` (`Int @id @default(autoincrement())`), `email` (`String @unique`), `name` (`String?`), and `posts` (`Post[]`).
  - `Post`: `id` (`Int @id @default(autoincrement())`), `title` (`String`), `content` (`String?`), `published` (`Boolean @default(false)`), `author` (`User @relation(fields: [authorId], references: [id])`), and `authorId` (`Int`).
- Checked the local PostgreSQL server version (`PostgreSQL 17.11`) and updated `prisma.config.ts` to use `postgres17` capabilities alongside `postgresDriver`.
- Ran `npx prisma contract emit` to generate `src/prisma/contract.json` and `src/prisma/contract.d.ts`.

## 3. Created tables in PostgreSQL

- Ran `npx prisma db init` against `DATABASE_URL` from `.env` (`postgresql://postgres@localhost:5435/n10_n10_agy_neon_bare_r5`).
- Verified the created `User` and `Post` tables in PostgreSQL, including primary keys (`User_pkey`, `Post_pkey`), unique constraint on `User.email` (`User_email_key`), default `false` on `Post.published`, foreign key `Post_authorId_fkey` referencing `User.id`, and index `Post_authorId_idx_e47547ed`.

## 4. Added and verified `script.ts`

- Created `script.ts` at the project root using `db` from `./src/prisma/db`:
  - Creates a `User` (with a unique email per run using `randomUUID()` so repeated runs succeed cleanly) with two nested `Post` records via `db.orm.public.User.create({ ..., posts: (posts) => posts.create([...]) })` — one published post with content and one draft post omitting optional `content` and relying on `published` defaulting to `false`.
  - Queries and prints all users together with their posts via `db.orm.public.User.include('posts').all()`.
  - Closes the database connection in a `finally` block with `await db.close()`.
- Verified with:
  - `npx tsc --noEmit` (passed with no errors)
  - `npx tsx script.ts` (ran cleanly on initial and repeated runs, printing every user with their posts)
  - `npm ls prisma @prisma/orm-postgres` (confirmed Prisma 8 packages installed and `@prisma/client` absent)
