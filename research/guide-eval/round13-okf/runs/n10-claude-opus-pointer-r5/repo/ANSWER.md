# Adding Prisma ORM to notes-api

## Which version is "current"

I checked the npm dist-tags on 2026-12-09:

| package | `latest` |
|---|---|
| `prisma` | **8.0.0-rc.42** |
| `@prisma/client` | 7.10.1 |
| `@prisma/adapter-pg` | 7.10.1 |
| `@prisma/orm-postgres` | 8.0.0-rc.28 |

The current Prisma from npm is **Prisma 8**. Prisma has put its release candidate on `latest`. Prisma 8 has no
`@prisma/client`: its Postgres client is `@prisma/orm-postgres`. The `7.10.1` on `@prisma/client@latest` is the
older major version, so I did **not** install `@prisma/client` or `@prisma/adapter-pg`. This is what the kit story
`worklore-kit/libraries/current-prisma-from-npm-is-prisma-8-but-prisma-client-latest.md` describes. Its
preconditions match this project (Node 26, PostgreSQL URL in `.env`, TypeScript). I checked its claims against
npm today rather than relying on them.

Note: Prisma 8 is still a release candidate. If you would rather use the stable Prisma 7 line, that is a
deliberate downgrade with a different setup (`schema.prisma`, `@prisma/client` + `@prisma/adapter-pg`).

## What I did

1. `npx prisma@latest orm init --yes --target postgres --authoring psl`
   - Installed `prisma@8.0.0-rc.42` (dev) and `@prisma/orm-postgres@8.0.0-rc.28` plus the packages it needs
     (`pg`, `@types/pg`, `dotenv`, `temporal-polyfill`, `@prisma/orm-*`).
   - Created `prisma.config.ts`, `src/prisma/contract.prisma`, `src/prisma/db.ts`, `prisma-8.md` (Prisma's quick
     reference), `.env.example` and `.gitattributes`. Added a `contract:emit` npm script and `"types": ["node"]` to
     `tsconfig.json`. Added `node_modules/` and `dist/` to `.gitignore`.
   - `.env` was not modified. `--yes` stops the init from waiting for interactive answers.
2. Replaced the scaffold's example models in `src/prisma/contract.prisma` with the ones you asked for:

   ```prisma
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

   I removed the scaffold's extra `username`, `createdAt` and `updatedAt` fields because the task didn't ask for them.
3. `npx prisma contract emit` generated `src/prisma/contract.json` and `contract.d.ts` (commit both).
4. `npx prisma db init` created the tables in the (previously empty) database. The result was `User` (unique
   `email`) and `Post` (`published boolean NOT NULL DEFAULT false`), a foreign key `Post.authorId → User.id`,
   and an index on `authorId`. It also signed the database with the contract and wrote `migrations/` (the
   `db` ref and a contract snapshot), which is where Prisma 8 records the database state for later
   migrations.
5. Added `script.ts`. In one transaction it creates a user with two posts: one published with content, and one
   that uses the defaults (no content, `published: false`). It then prints every user with their posts
   (`db.orm.public.User.include('posts', ...).all()`) and calls `db.close()` so the process exits.
   The email includes a timestamp, so you can run the script more than once without hitting the unique constraint.

## Verification

- `npx tsx script.ts` runs and prints the user with both posts, read back from Postgres.
- `npx tsc --noEmit` passes.
- `npm ls` shows `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28`. `@prisma/client` is not installed.
- `npm run dev` (the existing `src/index.ts`) still runs.

The database now contains one user and two posts from the verification run.

## Usage

```bash
npx tsx script.ts            # create a user + 2 posts, print all users with posts
npx prisma contract emit     # after editing src/prisma/contract.prisma
npx prisma db init           # create missing tables (additive only)
```

The in-memory store in `src/index.ts` is unchanged. Switching it to `db` is the natural next step.
Nothing was committed, deployed or sent to an external service.
