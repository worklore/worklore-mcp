# Adding Prisma ORM

## Which version is "current"

- `npm view prisma dist-tags` gives `latest: 8.0.0-rc.42`. Prisma has put the Prisma 8 release candidate on `latest`.
- `npm view @prisma/client dist-tags` still gives `latest: 7.10.1`. That isn't a mismatch: Prisma 8 doesn't use `@prisma/client` at all. Its client package is `@prisma/orm-postgres`, which `prisma@8.0.0-rc.42` itself depends on (latest = `8.0.0-rc.28`).

So this project uses **Prisma 8** (`prisma@8.0.0-rc.42` + `@prisma/orm-postgres@8.0.0-rc.28`), and `@prisma/client` is not installed.
Note that 8.x is still a release candidate. If you'd rather use the stable line, it is 7.10.1. That is a different setup (`schema.prisma`, `@prisma/client`, `@prisma/adapter-pg`).

## What I did

1. `npx prisma@8.0.0-rc.42 orm init --yes --target postgres --authoring psl`
   - Added `prisma.config.ts` (reads `DATABASE_URL` from `.env`), `src/prisma/contract.prisma`,
     `src/prisma/db.ts` (exports `db`), `prisma-8.md` (quick reference), `.env.example` and `.gitattributes`.
   - Installed `prisma` (dev dependency), `@prisma/orm-postgres` and its runtime dependencies (`pg`, `dotenv`, …).
   - Small edits to existing files: `tsconfig.json` got `"types": ["node"]`, `.gitignore` got `node_modules/` and `dist/`,
     and `package.json` got a `contract:emit` script. `.env` was not touched.
2. Replaced the scaffold's example models in `src/prisma/contract.prisma` with:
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
3. `npx prisma contract emit` generated `src/prisma/contract.json` and `contract.d.ts`. Both should be committed.
4. `npx prisma db init` created the tables in the empty database: `User` (unique `email`) and `Post`
   (`published boolean NOT NULL DEFAULT false`, foreign key `authorId → User.id`, index on `authorId`).
   It also wrote `migrations/` (the contract snapshot and the `db` ref).
   I checked the tables with `psql \d`.
5. Added `script.ts`. In one transaction it creates a user with two posts: one published, and one draft that leaves out
   `content` and `published`, so the default applies. It then prints every user with their posts
   (`db.orm.public.User.include("posts").all()`) and closes the connection pool.
   The email is made unique per run, so the script can be run again without hitting the unique constraint.

## Verification

- `npx tsx script.ts` printed the new user and both posts. The draft came back with `content: null, published: false`.
- `npx tsc --noEmit` passes.
- `npm ls` shows `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28`, and no `@prisma/client`.

## Usage

```bash
npx tsx script.ts          # create a user + 2 posts, list all users with posts
npx prisma contract emit   # after editing src/prisma/contract.prisma
```

After changing the models on a database that already has tables, use Prisma 8's migration commands
(`prisma migration plan` / `prisma db migrate`, see `prisma-8.md`), not `db init`.

The CLI prints "Prisma agent skills are out of date … run prisma skills sync". I left that alone: it sets up coding-agent
skill files and has nothing to do with the app.
