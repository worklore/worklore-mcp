# Prisma ORM Setup Summary

## 1. Version & Environment Check

Before installing, we checked the current npm dist-tags and local environment:

- `prisma@latest`: `8.0.0-rc.42` (Prisma 8)
- `@prisma/orm-postgres@latest`: `8.0.0-rc.28`
- `@prisma/client@latest`: `7.10.1` (Prisma 7 legacy package; not used in Prisma 8)
- Node.js: `v26.13.0` (meets Node 22+ requirement)
- PostgreSQL (from `.env` `DATABASE_URL`): `PostgreSQL 17.11` (meets PostgreSQL 15+ requirement)

Because `prisma@latest` is Prisma 8, we initialized the project with Prisma 8 and `@prisma/orm-postgres` instead of `@prisma/client`.

## 2. Project Initialization

Ran:

```bash
npx --yes prisma@latest orm init --yes --target postgres --authoring psl
```

This installed `prisma` (`8.0.0-rc.42`, devDependency), `@prisma/orm-postgres` (`8.0.0-rc.28`), its matching `@prisma/orm-*` platform packages, `pg`, `@types/pg`, `dotenv`, and `temporal-polyfill`, and scaffolded:

- `prisma.config.ts` — CLI config pointing at `src/prisma/contract.prisma` and `process.env['DATABASE_URL']`
- `src/prisma/contract.prisma` — PSL data contract
- `src/prisma/db.ts` — typed PostgreSQL ORM client (`db`)
- `prisma-8.md` — quick reference
- Updated `package.json`, `tsconfig.json`, `.gitignore`, `.gitattributes`, and `.env.example`

## 3. Data Model (`src/prisma/contract.prisma`)

Replaced the starter models with `User` and `Post`:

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

## 4. Contract Emission & Database Initialization

1. Emitted the compiled contract and TypeScript definitions (`src/prisma/contract.json` and `src/prisma/contract.d.ts`):
   ```bash
   npx prisma contract emit
   ```
2. Created the tables, constraints, and indexes in the local PostgreSQL database configured in `.env`:
   ```bash
   npx prisma db init
   ```
   This created `"User"` (with primary key `"User_pkey"` and unique constraint `"User_email_key"` on `email`) and `"Post"` (with primary key `"Post_pkey"`, default `false` on `published`, index `"Post_authorId_idx_e47547ed"`, and foreign key `"Post_authorId_fkey"` referencing `"User"(id)`).

## 5. Script (`script.ts`)

Added `script.ts` at the project root:

- Imports `db` from `./src/prisma/db.js`.
- Uses `db.transaction(...)` to create a new `User` (with a unique email per run so the script can be re-run safely) and two `Post` rows linked to that user (`authorId: user.id`) — one published post with content and one draft post omitting `content` and `published` (exercising nullable `content` and default `published: false`).
- Queries every user with their posts via `await db.orm.public.User.include('posts').all()` and prints the result as JSON.
- Closes the connection pool in a `finally` block via `await db.close()`.

## 6. Verification

- `npx tsc --noEmit` — passed with no errors.
- `npx tsx script.ts` — created a user with two posts and printed all users with their posts, then exited cleanly:
  ```json
  [
    {
      "email": "alice-afd32e0a@example.com",
      "id": 1,
      "name": "Alice",
      "posts": [
        {
          "authorId": 1,
          "content": "First post using @prisma/orm-postgres.",
          "id": 1,
          "published": true,
          "title": "Hello Prisma 8"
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
- `npm ls prisma @prisma/orm-postgres` — confirmed `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28`.
- `npm ls @prisma/client` — confirmed `@prisma/client` is not installed.
- `psql "$DATABASE_URL" -c '\d "User"' -c '\d "Post"'` — confirmed table columns, defaults, unique constraint, index, and foreign key in PostgreSQL.
- `npm run dev` — confirmed existing entry point (`src/index.ts`) still runs cleanly.
