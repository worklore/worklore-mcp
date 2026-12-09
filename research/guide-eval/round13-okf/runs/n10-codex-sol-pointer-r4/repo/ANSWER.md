# Prisma ORM setup

- Checked npm's current tags: `prisma@latest` is **8.0.0-rc.42** (a release candidate), and `@prisma/orm-postgres@latest` is **8.0.0-rc.28**. Installed those versions and recorded their resolved dependencies in `package-lock.json`. Prisma 8 uses `@prisma/orm-postgres`; it does not require `@prisma/client`.
- Added `prisma.config.ts`, loading the existing local PostgreSQL connection from `.env`. Configured PostgreSQL 17 capabilities after checking the server reports 17.11. Left `.env` unchanged and ignored by Git.
- Defined `User` and `Post` in `src/prisma/contract.prisma`, with generated integer IDs, unique user email, nullable name/content, `published` defaulting to `false`, and a required author foreign key on every post.
- Generated the typed contract and database client in `src/prisma/`, and ran `prisma db init --yes` against the empty local database. It created both tables, the unique email constraint, author index, and author foreign key. Prisma's database snapshot and reference are in `migrations/`.
- Added root `script.ts`. It creates one user and two posts atomically, prints every user with their posts as formatted JSON, and closes the database connection. Each run uses a fresh email so it can be repeated.
- Kept npm's cache inside this project and disabled automatic npm audits in `.npmrc`.

## Run

```sh
npx tsx script.ts
```

After editing the models, regenerate the contract with `npm run contract:emit`.

## Verification

- `npx tsx script.ts` succeeded and printed the created user with two posts; both had `published: false` and the second had `content: null`.
- `npx tsc --noEmit` passed.
- `npx prisma db verify` confirmed the database schema and signature match the contract.
- `git diff --check` passed.
- Confirmed installed versions with `npm ls prisma @prisma/orm-postgres @prisma/client`.

The sample user and two posts remain in the local database.
