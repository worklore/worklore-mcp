# Prisma ORM setup

- Checked npm's current dist-tags: `prisma@latest` is **8.0.0-rc.42** (a release candidate). Installed it and committed reproducibility information in `package-lock.json`. Prisma 8 uses `@prisma/orm-postgres`, whose current version is **8.0.0-rc.28**; the CLI scaffold selected that version and its companion packages. `@prisma/client@latest` is still 7.10.1 and is not used.
- Added `prisma.config.ts`, the PostgreSQL client in `src/prisma/db.ts`, and the schema in `src/prisma/contract.prisma`, along with generated `contract.json` and `contract.d.ts`. Configuration loads the existing `.env` and targets the actual local PostgreSQL 17 server.
- Defined `User` with an auto-incrementing ID, unique required email, optional name, and posts. Defined `Post` with an auto-incrementing ID, required title, optional content, `published` defaulting to `false`, and a required author foreign key.
- Ran `npx prisma contract emit` and `npx prisma db init --yes`. The local database now contains both tables, the email unique constraint, author index, and foreign key. Prisma also saved its initial database contract snapshot/ref under `migrations/`; this setup uses database initialization rather than a SQL migration file.
- Added root `script.ts`. It creates a user and two posts atomically, reads every user with their posts, prints formatted JSON, and closes the client. Each run uses a new email and adds another user with two posts.

Run the example from the project root:

```sh
npx tsx script.ts
```

Verified the command successfully against the local database, with one user and two posts printed. Both posts defaulted to `published: false`; omitted content read back as `null`. `npx tsc --noEmit` passed. Separate database checks confirmed that duplicate emails, nonexistent authors, and missing authors are rejected; these checks rolled back their changes.

After editing the schema, regenerate its companions with `npm run contract:emit`. The generated `prisma-8.md` contains the installed version's quick reference.
