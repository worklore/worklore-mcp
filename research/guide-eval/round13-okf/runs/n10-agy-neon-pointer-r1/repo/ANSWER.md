# Adding Prisma ORM (Prisma 8) to `notes-api`

## 1. Checked current npm versions and environment prerequisites

- Checked npm `dist-tags`:
  - `prisma@latest`: `8.0.0-rc.42` (Prisma 8)
  - `@prisma/orm-postgres@latest`: `8.0.0-rc.28`
  - `@prisma/client@latest`: `7.10.1` (Prisma 7 only; Prisma 8 does not use `@prisma/client` and instead uses `@prisma/orm-postgres`)
- Verified local runtime prerequisites:
  - Node.js `v26.13.0` (satisfies Node 22+)
  - PostgreSQL `17.11` reachable via `DATABASE_URL` in `.env` (satisfies PostgreSQL 15+, initially empty with no relations)

## 2. Initialized Prisma 8 for PostgreSQL

- Installed existing project dependencies with `npm install`.
- Ran non-interactive Prisma 8 initialization:
  ```bash
  npx --yes prisma@latest orm init --yes --target postgres --authoring psl
  ```
- This installed `prisma@8.0.0-rc.42` (devDependency) and `@prisma/orm-postgres@8.0.0-rc.28` (along with its peer/runtime packages `@prisma/orm-family-sql`, `@prisma/orm-framework`, `@prisma/orm-target-postgres`, `@prisma/orm-toolchain`, `pg`, `@types/pg`, `dotenv`, `temporal-polyfill`) without installing `@prisma/client`.
- It scaffolded `prisma.config.ts`, `src/prisma/contract.prisma`, `src/prisma/db.ts`, `prisma-8.md`, `.env.example`, and updated `package.json`, `tsconfig.json`, and `.gitignore`.
- Updated `prisma.config.ts` to use `postgres17` (matching the local PostgreSQL 17.11 server) in `requiredCapabilities: [...postgres17, ...postgresDriver]`.

## 3. Modeled `User` and `Post` and emitted the contract

Defined the requested models in `src/prisma/contract.prisma`:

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

Then emitted the compiled contract artifacts (`src/prisma/contract.json` and `src/prisma/contract.d.ts`):

```bash
npx prisma contract emit
```

## 4. Created the database tables

Applied the contract to the local PostgreSQL database and recorded the contract signature:

```bash
npx prisma db init
```

This created:
- Table `"public"."User"` (`id` serial primary key, `email` unique not null, `name` nullable)
- Table `"public"."Post"` (`id` serial primary key, `title` not null, `content` nullable, `published` boolean not null default `false`, `authorId` not null foreign key referencing `"User"(id)` with index `Post_authorId_idx_e47547ed`)

## 5. Added `script.ts`

Created `script.ts` at the project root using `db` from `./src/prisma/db`:
- Generates a unique email per run so the script can be executed repeatedly without unique-constraint conflicts.
- Creates a `User` with two nested `Post` records via `db.orm.public.User.create(...)` (one with `content` and `published: true`, and one omitting optional `content` and `published` so they default to `null` and `false`).
- Queries all users along with their posts via `db.orm.public.User.include('posts').all()` and prints them as formatted JSON.
- Closes the database pool in a `finally` block via `await db.close()`.

## 6. Verification

- `npm ls prisma @prisma/orm-postgres`: confirmed `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28` are installed.
- `npm ls @prisma/client`: confirmed `@prisma/client` is not installed.
- `npx prisma db verify`: confirmed the live PostgreSQL schema and contract signature match `src/prisma/contract.json`.
- `npx tsc --noEmit`: passed with no type errors.
- `npx tsx script.ts`: created a user with two posts and printed the user with both posts (confirming `published: false` and `content: null` on the second post), exiting cleanly.
- `npm run dev`: confirmed existing `src/index.ts` still runs cleanly (`notes-api ready`).
