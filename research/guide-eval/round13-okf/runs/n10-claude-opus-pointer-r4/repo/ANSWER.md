# Adding Prisma ORM to notes-api

## Which version is "current"

On npm today (2026-12-09) the tags point to different major versions:

| package | `latest` tag |
|---|---|
| `prisma` (CLI) | **8.0.0-rc.42** |
| `@prisma/client` | 7.10.1 |
| `@prisma/orm-postgres` | 8.0.0-rc.28 |

Prisma has put the 8.0 release candidate on `latest` for the CLI. Prisma 8 does not use
`@prisma/client`. Its PostgreSQL client is `@prisma/orm-postgres`, which Prisma's own npm
maintainers publish from `github.com/prisma/orm`. `@prisma/client@latest` is still on the 7 line.
Because the task asked for the **current version from npm**, I used **Prisma 8 (8.0.0-rc.42 CLI,
8.0.0-rc.28 client)** and did **not** install `@prisma/client`.

Keep in mind that this is a release candidate and not a final release. If you'd rather use
the stable 7 line (`prisma`/`@prisma/client` 7.10.1 with `schema.prisma` and `prisma generate`),
that is a different setup, and I can switch it over.

I found this through the worklore kit story `worklore-kit/libraries/current-prisma-from-npm-is-prisma-8-but-prisma-client-latest.md`.
I checked each of its claims against npm and the installed CLI instead of taking them on trust. They
all still hold, though the version numbers have changed since it was written (rc.33 then, rc.42 now).

## What I did

1. **Scaffolded Prisma 8.** I ran `npx prisma@8.0.0-rc.42 orm init --yes --target postgres --authoring psl`.
   The `--yes` flag keeps it from stopping to ask questions. This step:
   - added `prisma` (dev) and `@prisma/orm-postgres` plus its companion packages, `pg` and `dotenv` to `package.json`
   - created `prisma.config.ts`, `src/prisma/contract.prisma`, `src/prisma/db.ts`, `prisma-8.md` (a quick reference), `.env.example` and `.gitattributes`
   - added `"types": ["node"]` to `tsconfig.json` and added `dist/` to `.gitignore`. I removed a duplicate `node_modules/` line it had added.
2. **Defined the models** in `src/prisma/contract.prisma`. I replaced the starter models with:
   - `User`: `id` (autoincrement PK), `email` (unique), `name` (optional), `posts`
   - `Post`: `id` (autoincrement PK), `title`, `content` (optional), `published` (default `false`), and one `author` (a required `authorId` → `User.id` foreign key)
3. **Generated the contract** with `npx prisma contract emit`, which writes `src/prisma/contract.json` and
   `contract.d.ts`. Commit both files.
4. **Created the tables** with `npx prisma db init` against the `DATABASE_URL` in `.env` (local PostgreSQL 17,
   which was empty). It created the tables `"User"` and `"Post"`, the unique constraint on email, an index on
   `authorId` and the foreign key. I checked the result with `psql \d`. `published` is `boolean NOT NULL DEFAULT false`.
   This step also wrote a `migrations/` folder containing a snapshot of the contract.
5. **Added `script.ts`** at the project root. In one transaction it creates a user and two posts (one
   published, one draft that takes the `published` default). It then prints every user with their posts
   using `db.orm.public.User.include('posts').all()` and closes the pool so the process exits.
   The email has a timestamp in it, so you can run the script again without hitting the unique constraint.

## Verification

- `npx tsx script.ts` runs and prints the new user with both posts. The draft came back `published: false`
  from the database default.
- `npx tsc --noEmit` passes.
- `npm ls` shows `prisma@8.0.0-rc.42` and `@prisma/orm-postgres@8.0.0-rc.28`, and `@prisma/client` is not installed.

## Notes

- `src/index.ts` (the in-memory store) is unchanged. You can move it to `db` from `./prisma/db` when you're ready.
- The CLI prints "Prisma agent skills are out of date… Run: prisma skills sync". This only affects
  agent skill files, not the database or the client, so I left it alone.
- Nothing was published or reported to any external service. That includes not recording a
  reproduction for the worklore story.
