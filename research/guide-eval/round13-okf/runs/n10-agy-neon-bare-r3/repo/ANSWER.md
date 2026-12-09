# Prisma ORM Setup Summary

## Overview

Added **Prisma ORM 8** (the current `latest` release on npm: `prisma@8.0.0-rc.42` with `@prisma/orm-postgres@8.0.0-rc.28`) to the project, configured against the local PostgreSQL 17.11 database in `.env`, modeled `User` and `Post`, applied the initial migration to create the tables, and added a runnable root `script.ts`.

## What Was Done

### 1. Installed and Initialized Prisma ORM 8
- Installed the current `prisma` CLI (`8.0.0-rc.42`) and initialized Prisma ORM for PostgreSQL with PSL authoring via:
  ```bash
  npx prisma orm init --yes --target postgres --authoring psl
  ```
- This installed the Prisma 8 PostgreSQL runtime and peer packages (`@prisma/orm-postgres`, `@prisma/orm-family-sql`, `@prisma/orm-framework`, `@prisma/orm-target-postgres`, `@prisma/orm-toolchain`, `pg`, `@types/pg`, `dotenv`, `temporal-polyfill`) and scaffolded:
  - `prisma.config.ts`
  - `src/prisma/contract.prisma`
  - `src/prisma/db.ts`
  - `src/prisma/contract.json` and `src/prisma/contract.d.ts`
  - Updated `package.json` (added `contract:emit` script and dependencies), `tsconfig.json`, `.gitignore`, `.gitattributes`, `.env.example`, and `prisma-8.md`.
- Checked the local PostgreSQL server version (`17.11`) and updated `prisma.config.ts` to use `postgres17` capabilities (`[...postgres17, ...postgresDriver]`) while reading `DATABASE_URL` from `.env` via `dotenv/config`.

### 2. Modeled `User` and `Post` in `src/prisma/contract.prisma`
Defined the Prisma 8 PSL data contract (`// use prisma-8`):
- **`User`**:
  - `id`: `Int @id @default(autoincrement())`
  - `email`: `String @unique`
  - `name`: `String?`
  - `posts`: `Post[]`
- **`Post`**:
  - `id`: `Int @id @default(autoincrement())`
  - `title`: `String`
  - `content`: `String?`
  - `published`: `Boolean @default(false)`
  - `author`: `User @relation(fields: [authorId], references: [id])`
  - `authorId`: `Int`

Emitted the contract artifacts (`src/prisma/contract.json` and `src/prisma/contract.d.ts`) with:
```bash
npx prisma contract emit
```

### 3. Created Tables in PostgreSQL
Planned and applied the initial migration against the local PostgreSQL database configured in `.env`:
```bash
npx prisma migration plan --name init
npx prisma db migrate
```
- Generated the migration package under `migrations/app/20261209T0420_init/` (and contract snapshot under `migrations/snapshots/`).
- Created tables `"public"."User"` and `"public"."Post"` with primary keys, unique constraint `User_email_key` on `User(email)`, index on `Post(authorId)`, foreign key `Post_authorId_fkey` referencing `User(id)`, and `published` defaulting to `false`.
- Signed the database with the emitted contract and advanced the `db` ref (`migrations/app/refs/db.json`).

### 4. Added `script.ts` at the Project Root
Created `script.ts` importing `db` from `./src/prisma/db.js`:
- Uses `db.orm.public.User.create(...)` with a nested `posts` create callback to insert a new user (with a unique email per run so repeated runs succeed cleanly) and two posts (one with `content` and `published: true`, and one omitting `content` and `published` so `content` is `null` and `published` defaults to `false`).
- Queries all users with their posts via `await db.orm.public.User.include('posts').all()` and prints the JSON output.
- Closes the database pool in a `finally` block (`await db.close()`) so the script exits cleanly.

## Verification
- `npx tsc --noEmit` — passed with zero errors.
- `npx tsx script.ts` — ran cleanly (verified across repeated invocations), creating a user with two posts and printing all users with their nested posts.
- `npx prisma db verify` — confirmed the live database's contract signature and schema match `src/prisma/contract.json`.
- `npm run dev` — confirmed the existing dev script still runs cleanly.
