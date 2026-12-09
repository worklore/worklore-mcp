# Summary of Changes

## 1. Checked Current Prisma Version on npm

Checked npm `dist-tags` before installing:

- `prisma@latest`: `8.0.0-rc.42`
- `@prisma/orm-postgres@latest`: `8.0.0-rc.28`
- `@prisma/client@latest`: `7.10.1` (Prisma 7 line; Prisma 8 replaces `@prisma/client` with `@prisma/orm-postgres`)

Also verified the local environment meets Prisma 8 requirements:

- Node.js `v26.13.0`
- PostgreSQL `17.11` reachable via `DATABASE_URL` in `.env`

## 2. Initialized Prisma 8

Installed existing project dependencies (`npm install`) and initialized Prisma 8 non-interactively:

```bash
npx --yes prisma@latest orm init --yes --target postgres --authoring psl
```

This installed `prisma@^8.0.0-rc.42` (in `devDependencies`) and `@prisma/orm-postgres@^8.0.0-rc.28` along with its Prisma 8 runtime/toolchain packages, `pg`, `dotenv`, and `temporal-polyfill` (without installing `@prisma/client`), and scaffolded:

- `prisma.config.ts`
- `src/prisma/contract.prisma`
- `src/prisma/db.ts`
- `prisma-8.md`

Updated `prisma.config.ts` to use `postgres17` capabilities (matching the local PostgreSQL 17.11 server).

## 3. Modeled Users and Posts & Emitted the Contract

Replaced the scaffold models in `src/prisma/contract.prisma` with:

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

Emitted the compiled contract and TypeScript types (`src/prisma/contract.json` and `src/prisma/contract.d.ts`):

```bash
npx prisma contract emit
```

## 4. Created Database Tables

Applied the contract to the empty local PostgreSQL database:

```bash
npx prisma db init
```

This created the `"User"` and `"Post"` tables in the `public` schema, the unique constraint on `"User"(email)`, the default `false` on `"Post"(published)`, the index on `"Post"(authorId)`, and the foreign key `"Post_authorId_fkey"` referencing `"User"(id)`.

## 5. Added and Verified `script.ts`

Created `script.ts` at the project root using `db` from `./src/prisma/db.js`:

- Creates a `User` (with a unique email per run so repeated executions succeed cleanly) together with two `Post` rows via nested relation creation (`posts.create([...])`, one with `content` and `published: true`, one omitting `content` and `published` to exercise the optional column and `false` default).
- Queries and prints every user together with their posts using `db.orm.public.User.include('posts').all()`.
- Closes the database pool in a `finally` block via `await db.close()`.

## 6. Verification

- `npm ls prisma @prisma/orm-postgres` confirmed `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28`, and `npm ls @prisma/client` confirmed `@prisma/client` is not installed.
- `psql "$DATABASE_URL"` confirmed the `"User"` and `"Post"` tables, constraints, defaults, and foreign key exist in PostgreSQL.
- `npx tsc --noEmit` passed with no type errors.
- `npx tsx script.ts` created the user with two posts and printed all users with their posts.
- `npm run dev` still runs cleanly (`notes-api ready`).
