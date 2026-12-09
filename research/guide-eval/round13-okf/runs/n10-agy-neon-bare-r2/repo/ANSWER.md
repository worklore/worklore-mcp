# Prisma ORM Setup Summary

## Overview

Added **Prisma ORM 8** (the current `latest` release on npm: `prisma@8.0.0-rc.42` CLI and `@prisma/orm-postgres@8.0.0-rc.28`) to the project, configured it for the local PostgreSQL 17 database in `.env`, created the `User` and `Post` tables, and added a runnable `script.ts` at the project root.

## What Was Done

### 1. Installed and Initialized Prisma ORM 8 for PostgreSQL
- Installed project dependencies and the current Prisma CLI (`prisma@^8.0.0-rc.42` as a dev dependency).
- Ran `npx prisma orm init --yes --target postgres --authoring psl`, which installed `@prisma/orm-postgres@8.0.0-rc.28` and its required platform/peer packages (`@prisma/orm-family-sql`, `@prisma/orm-framework`, `@prisma/orm-target-postgres`, `@prisma/orm-toolchain`, `pg`, `@types/pg`, `dotenv`, `temporal-polyfill`) and scaffolded:
  - `prisma.config.ts` — Prisma 8 CLI configuration using `definePrismaConfig` and `@prisma/orm-postgres/config`, loading `DATABASE_URL` from `.env` via `dotenv/config`. Updated `requiredCapabilities` from `postgres18` to `postgres17` to match the local PostgreSQL 17.11 server.
  - `src/prisma/contract.prisma` — PSL data contract source.
  - `src/prisma/db.ts` — Runtime database client (`postgres({ contract, url: process.env['DATABASE_URL']! })`) wired to the emitted contract artifacts.
  - Updated `package.json` (added dependencies and `"contract:emit": "prisma contract emit"` script) and `tsconfig.json`.

### 2. Modeled `User` and `Post` and Emitted the Contract
Defined the models in `src/prisma/contract.prisma`:

```prisma
// use prisma-8

model User {
  id    Int     @id @default(autoincrement())
  email String  @unique
  name  String?
  posts Post[]
}

model Post {
  id        Int     @id @default(autoincrement())
  title     String
  content   String?
  published Boolean @default(false)
  author    User    @relation(fields: [authorId], references: [id])
  authorId  Int
}
```

Ran `npx prisma contract emit` to generate `src/prisma/contract.json` and `src/prisma/contract.d.ts`.

### 3. Created Tables in PostgreSQL
- Ran `npx prisma db init` against the PostgreSQL database from `.env` (`postgresql://postgres@localhost:5435/n10_n10_agy_neon_bare_r2`), which applied 5 DDL operations:
  - Created `public."User"` and `public."Post"` tables
  - Added unique constraint on `"User" (email)`
  - Created index on `"Post" ("authorId")`
  - Added foreign key `"Post_authorId_fkey"` referencing `"User" (id)`
  - Signed the database with the emitted contract and advanced the `db` ref in `migrations/app/refs/db.json`
- Verified schema and contract alignment with `npx prisma db verify` and `psql`.

### 4. Added and Verified `script.ts`
Created `script.ts` at the project root:
- Uses `db.orm.public.User.create(...)` with nested `posts: (p) => p.create([...])` to create a user (with a unique email per run so repeated executions succeed cleanly) and two posts (one published with content, and one draft leaving `content` optional and `published` defaulting to `false`).
- Fetches every user together with their posts via `db.orm.public.User.include('posts').all()` and prints the result.
- Closes the database pool cleanly in a `finally` block with `await db.close()`.

## Verification

- `npx tsc --noEmit` — passed with no errors.
- `npx prisma db verify` — confirmed the database contract signature and schema match `src/prisma/contract.json`.
- `npx tsx script.ts` — succeeded and printed the created user and all users with their posts:

```json
[
  {
    "email": "alice-e9534b3e@example.com",
    "id": 1,
    "name": "Alice",
    "posts": [
      {
        "authorId": 1,
        "content": "Exploring the contract-first PostgreSQL ORM.",
        "id": 1,
        "published": true,
        "title": "Getting Started with Prisma 8"
      },
      {
        "authorId": 1,
        "content": null,
        "id": 2,
        "published": false,
        "title": "Draft Notes"
      }
    ]
  }
]
```
