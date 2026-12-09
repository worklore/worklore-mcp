# Prisma ORM Setup Summary

## 1. Checked Environment and Current npm Versions

Before modifying the project, I checked the local environment and npm `dist-tags` (guided by `worklore-kit/libraries/current-prisma-from-npm-is-prisma-8-but-prisma-client-latest.md`):

- **Node.js:** `v26.13.0` (npm `11.20.0`)
- **PostgreSQL:** `PostgreSQL 17.11` reachable via `DATABASE_URL` in `.env` (initially empty)
- **`prisma` `latest` tag:** `8.0.0-rc.42` (`prev` is `7.10.1`)
- **`@prisma/orm-postgres` `latest` tag:** `8.0.0-rc.28`
- **`@prisma/client` `latest` tag:** `7.10.1` (Prisma 7 only; Prisma 8 replaces `@prisma/client` with `@prisma/orm-postgres`)

Because the current Prisma version on npm is Prisma 8, I installed Prisma 8 with `@prisma/orm-postgres` and did **not** install `@prisma/client`.

## 2. Initialized Prisma 8 for PostgreSQL

1. Installed existing dev dependencies with `npm install`.
2. Scaffolded Prisma 8 using:
   ```bash
   npx --yes prisma@latest orm init --yes --target postgres --authoring psl
   ```
   This installed `prisma@^8.0.0-rc.42` (devDependency) and `@prisma/orm-postgres@^8.0.0-rc.28` (along with its peer/companion `@prisma/orm-*` packages, `pg`, `@types/pg`, `dotenv`, and `temporal-polyfill`), updated `package.json`, `tsconfig.json`, and `.gitignore`, and created `prisma.config.ts`, `src/prisma/contract.prisma`, `src/prisma/db.ts`, `prisma-8.md`, `.env.example`, and `.gitattributes` while preserving `.env`.
3. Updated `prisma.config.ts` to use `postgres17` (matching the local PostgreSQL 17.11 server) in `requiredCapabilities`.

## 3. Modeled `User` and `Post` and Emitted the Contract

Replaced the starter models in `src/prisma/contract.prisma` with:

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

Then emitted the compiled contract and types (`src/prisma/contract.json` and `src/prisma/contract.d.ts`) via:

```bash
npx prisma contract emit
```

## 4. Created Database Tables

Initialized the empty PostgreSQL database against the emitted contract with:

```bash
npx prisma db init
```

This applied 5 operations in `public`:
- Created table `"User"` (`id` primary key autoincrement, `email` not null + unique constraint `"User_email_key"`, nullable `name`)
- Created table `"Post"` (`id` primary key autoincrement, `title` not null, nullable `content`, `published` boolean not null default `false`, `authorId` not null)
- Created index `"Post_authorId_idx_e47547ed"` and foreign key `"Post_authorId_fkey"` referencing `"User"("id")`
- Signed the database with contract hash `553bd802774d8a8a211c2c76a38092aecdbbef5fe5b12b711f1b8482f93cb7be` and recorded the ref in `migrations/`

## 5. Added `script.ts`

Created `script.ts` at the project root using the Prisma 8 runtime client (`import { db } from './src/prisma/db.js'`):

- Creates a user (using a unique email per run so repeated runs do not fail on the unique `email` constraint) together with two posts via nested `posts: (posts) => posts.create([...])` — one published post with content and one draft post omitting `content` and `published` (verifying optional `content` and `published` defaulting to `false`).
- Queries and prints every user along with their posts via `db.orm.public.User.include('posts').all()`.
- Closes the database pool in a `finally` block via `await db.close()`.

## 6. Verification

- `npm ls prisma @prisma/orm-postgres`: confirmed `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28` are installed, and `@prisma/client` is not installed.
- `psql` schema inspection (`\dt`, `\d "User"`, `\d "Post"`): confirmed both tables, columns, defaults, unique constraint, index, and foreign key exist in PostgreSQL.
- `npx tsc --noEmit`: passed with no type errors.
- `npx tsx script.ts`: exited `0` and printed the created user together with both posts (`published: true` on the first, `content: null` and `published: false` on the second).
- `npx tsx src/index.ts`: still runs cleanly (`notes-api ready`).
