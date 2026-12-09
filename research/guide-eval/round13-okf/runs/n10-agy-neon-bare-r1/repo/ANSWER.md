# Prisma ORM Setup Summary

## 1. Installed Current Prisma ORM (Prisma 8)

Checked npm dist-tags before installing:
- `prisma@latest`: `8.0.0-rc.42`
- `@prisma/orm-postgres@latest`: `8.0.0-rc.28`
- `@prisma/client@latest`: `7.10.1` (not used — Prisma 8 replaces `@prisma/client` with target-specific ORM packages such as `@prisma/orm-postgres`)

Installed dependencies and scaffolded Prisma 8 for PostgreSQL with PSL authoring:

```bash
npm install
npx --yes prisma@latest orm init --yes --target postgres --authoring psl
```

This installed `prisma@8.0.0-rc.42` (devDependency), `@prisma/orm-postgres@8.0.0-rc.28` (and its Prisma 8 ORM runtime/toolchain packages, `pg`, `@types/pg`, `dotenv`, `temporal-polyfill`), and generated:
- `prisma.config.ts` — configures the Prisma 8 contract path (`./src/prisma/contract.prisma`) and reads `DATABASE_URL` from `.env` via `dotenv/config`.
- `src/prisma/contract.prisma` — PSL data contract.
- `src/prisma/db.ts` — exports the typed PostgreSQL `db` client using `@prisma/orm-postgres/runtime`.
- `prisma-8.md`, `.env.example`, `.gitattributes`, and updates to `package.json`, `tsconfig.json`, and `.gitignore`.

## 2. Modeled `User` and `Post` and Emitted the Contract

Updated `src/prisma/contract.prisma` with the requested models:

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

Emitted the compiled contract and TypeScript definitions (`src/prisma/contract.json` and `src/prisma/contract.d.ts`):

```bash
npx prisma contract emit
```

## 3. Created Tables in PostgreSQL

Applied the contract schema to the local PostgreSQL database configured in `.env`:

```bash
npx prisma db init
```

This created:
- Table `"User"` (`id` PK autoincrement, `email` NOT NULL with unique constraint `User_email_key`, nullable `name`)
- Table `"Post"` (`id` PK autoincrement, `title` NOT NULL, nullable `content`, `published` NOT NULL defaulting to `false`, `authorId` NOT NULL with index `Post_authorId_idx_e47547ed` and foreign key `Post_authorId_fkey` referencing `"User"("id")`)

## 4. Added and Verified `script.ts`

Created `script.ts` at the project root using `db` from `./src/prisma/db`:
- Creates a `User` and two `Post` rows inside a `db.transaction(...)` (generating a unique email if `alice@example.com` already exists so repeated runs also succeed).
  - First post omits `published` to exercise the `false` default.
  - Second post omits `content` (optional/nullable) and sets `published: true`.
- Queries all users together with their posts via `db.orm.public.User.include('posts').all()` and prints them as formatted JSON.
- Closes the database pool in a `finally` block with `await db.close()`.

## 5. Verification

- `npx tsc --noEmit` — passed with no errors.
- `npx tsx script.ts` — succeeded, created user `alice@example.com` with 2 posts, printed the user and posts JSON, and exited cleanly:

```json
[
  {
    "email": "alice@example.com",
    "id": 1,
    "name": "Alice",
    "posts": [
      {
        "authorId": 1,
        "content": "Hello from Prisma 8!",
        "id": 1,
        "published": false,
        "title": "First post"
      },
      {
        "authorId": 1,
        "content": null,
        "id": 2,
        "published": true,
        "title": "Second post"
      }
    ]
  }
]
```

- `npm ls prisma @prisma/orm-postgres` confirmed `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28` are installed and `@prisma/client` is not installed.
- Verified `"User"` and `"Post"` tables, columns, defaults, unique constraint, and foreign key directly in PostgreSQL `information_schema`.
