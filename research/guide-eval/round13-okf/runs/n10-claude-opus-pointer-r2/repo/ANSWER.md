# Adding Prisma ORM to notes-api

## Which version is "current"

I checked npm on 2026-12-09:

| package | `latest` tag |
|---|---|
| `prisma` | **8.0.0-rc.42** |
| `@prisma/client` | 7.10.1 |
| `@prisma/orm-postgres` | 8.0.0-rc.28 |

The current Prisma is **8**. Prisma has put the 8 release candidate on the `latest` tag. Prisma 8 doesn't use
`@prisma/client`; its PostgreSQL client is `@prisma/orm-postgres`. The fact that `@prisma/client@latest` is
still 7.10.1 doesn't mean 7 is current. It's just the last version of that package. So I set the project up on
Prisma 8 and **did not install `@prisma/client`**. This follows the kit story
`worklore-kit/libraries/current-prisma-from-npm-is-prisma-8-but-prisma-client-latest.md`. I ran its tag check
first, and the result matched what the story describes.

Note: Prisma 8 is still a release candidate. If you want the stable line, use Prisma 7 (`prisma` +
`@prisma/client` 7.10.1). That would be a different setup (`prisma init`, `prisma/schema.prisma`, `PrismaClient`).

## What I did

1. `npx prisma@latest orm init --yes --target postgres --authoring psl`
   (`--yes` keeps it from waiting for interactive answers). This added:
   - `prisma` 8.0.0-rc.42 (dev), and `@prisma/orm-postgres` 8.0.0-rc.28 plus its sibling packages, `pg` and `dotenv`
   - `prisma.config.ts`: points the CLI at the contract and reads `DATABASE_URL` from `.env`
   - `src/prisma/contract.prisma`: the models
   - `src/prisma/db.ts`: exports the `db` client
   - `prisma-8.md` (quick reference), `.env.example`, `.gitattributes`
   - small edits to `package.json` (deps, `contract:emit` script), `tsconfig.json` (`types: ["node"]`) and `.gitignore`
2. Replaced the starter models in `src/prisma/contract.prisma` with these:
   - `User`: `id` (autoincrement), `email` (`@unique`), `name` (optional), `posts Post[]`
   - `Post`: `id` (autoincrement), `title`, `content` (optional), `published Boolean @default(false)`,
     and `author` → `User` through `authorId` (each post has exactly one author)
3. `npx prisma contract emit` generated `src/prisma/contract.json` and `contract.d.ts`. Commit both.
4. `npx prisma db init` created the tables in the local database from `.env`. I previewed it with `--dry-run`
   first. It created:
   tables `User` and `Post`, a unique constraint on `User.email`, an index on `Post.authorId`, and the foreign key
   `Post.authorId → User.id`. It also wrote `migrations/` (the contract snapshot and the `db` ref).
5. Added `script.ts` at the root. It creates a user (Alice) with two posts: one published with content, and one
   draft that has no content and relies on the `published = false` default. It then prints every user with
   their posts (`db.orm.public.User.include("posts").all()`) and closes the connection. The email includes a
   timestamp so the script can run more than once without hitting the unique constraint.

## Verification

- `npx tsc --noEmit` passes.
- `npx tsx script.ts` exits 0 and prints the user with both posts (`published: true` / `published: false`,
  `content: null` on the draft). A second run prints two users, as expected.
- `npm ls prisma @prisma/orm-postgres @prisma/client` shows 8.0.0-rc.42 / 8.0.0-rc.28, and `@prisma/client` is not installed.
- `npx prisma migration status` reports nothing pending.

## Notes

- After you change the models: edit `contract.prisma`, run `npx prisma contract emit`, then update the database.
- Every CLI run prints "Prisma agent skills are out of date … Run: prisma skills sync". This is optional and has
  no effect on the project, so I didn't run it.
- `src/index.ts` (the in-memory store) is unchanged. Switching it over to `db` wasn't part of this task.
- The database now contains the rows the script wrote.
- Nothing was committed, pushed, published or reported anywhere.
