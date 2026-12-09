#!/usr/bin/env python3
"""Build the round 13 story set twice, from the same files: an OKF folder (kit/worklore-kit/) and the
corpus the local MCP server serves (mcp/corpus.json).

Base: the real MCP Server Kit 1.2.0 (21 published stories, unzipped in kit/base/). Added: the four test stories
in three new sections. n4, n6, n10 come from kit/stories/ (not on worklore.dev); s7 is fetched from the live site,
like build_kit.py does. Story files are written with build_kit.py's own concept(), so they carry the same OKF
frontmatter as the paid kit.
"""
import json, re, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.home() / "projects/worklore/scripts"))
import build_kit as bk  # noqa: E402

OUT = HERE / "worklore-kit"
BASE = HERE / "base"
FOLDER = "worklore-kit"

NEW = [  # (section dir, title, description, [(test id, slug, source)])
    ("libraries", "Add and upgrade libraries", "Packages that moved or split, and what npm's latest tag does not tell you.",
     [("n6", "2026-11-02-the-hedera-javascript-sdk-moved-to-hiero-ledger-sdk-and-npm-d", "local"),
      ("n10", "2026-11-01-current-prisma-from-npm-is-prisma-8-but-prisma-client-latest", "local")]),
    ("agents", "Run coding agents in scripts", "Headless agent runs, sandboxes and eval harnesses.",
     [("n4", "2026-11-09-codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0", "local")]),
    ("integrations", "Connect third-party APIs", "OAuth and API quirks of services the docs don't mention.",
     [("s7", "2026-04-15-intervals-icu-oauth-quirks-no-refresh-token-duplicate-scope-", "live")]),
]

AGENTS_BLOCK = f"""## worklore kit (./{FOLDER})
- Before you change this project, read ./{FOLDER}/START-HERE.md.
- Open only the section index that matches the task, then the stories whose titles match it.
- Run a story's "Check if this applies to you" before using its steps, and apply only what matches this project.
- When a story names a tool, flag or version, check that it is still current before relying on it."""


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(BASE / "worklore-mcp-server-kit", OUT) if (BASE / "worklore-mcp-server-kit").exists() else shutil.copytree(BASE, OUT)
    corpus = []
    # The 21 kit stories, as the MCP corpus: the published markdown and API record from worklore.dev.
    kit = json.loads((Path.home() / "projects/worklore/kits/mcp-server/kit.json").read_text())
    seen = set()
    for sec in kit["sections"]:
        for slug in sec["stories"]:
            if slug in seen:
                continue
            seen.add(slug)
            api = json.loads(bk.fetch(f"{bk.BASE}/v1/stories/{slug}"))
            corpus.append(entry(slug, bk.fetch(f"{bk.BASE}/s/{slug}.md"), api, None))
    paths = {}
    for d, _, _, items in NEW:
        for _, slug, _ in items:
            paths[slug] = f"{d}/{bk.short_name(slug)}.md"
    root_lines = (OUT / "index.md").read_text().rstrip("\n").splitlines()
    for d, title, desc, items in NEW:
        (OUT / d).mkdir()
        lines = [f"# {title}", "", desc, ""]
        for tid, slug, src in items:
            if src == "live":
                api = json.loads(bk.fetch(f"{bk.BASE}/v1/stories/{slug}"))
                md = bk.fetch(f"{bk.BASE}/s/{slug}.md")
            else:
                md = (HERE / "stories" / f"{tid}.md").read_text()
                meta, body = bk.split_frontmatter(md)
                md = re.sub(r"^visibility: .*$", "visibility: private", md, count=1, flags=re.M)
                api = {"title": meta.get("title", slug), "summary": bk.first_sentence(body_intro(body), 300),
                       "author": "yahhi", "date": meta.get("date", ""), "reproduced": {}, "tags": meta.get("tags", [])}
            (OUT / paths[slug]).write_text(bk.concept(slug, md, api, paths))
            lines.append(f"* [{api['title']}]({bk.short_name(slug)}.md) - {bk.first_sentence(api.get('summary') or '', 160)}")
            corpus.append(entry(slug, md, api, tid))
        (OUT / d / "index.md").write_text("\n".join(lines) + "\n")
        root_lines.append(f"* [{title}]({d}/index.md) - {desc}")
    root_lines[0] = "# worklore kit (worklore.dev)"
    root_lines[2] = "Real cases from developers who build with coding agents, written so your coding agent can use them while it works."
    (OUT / "index.md").write_text("\n".join(root_lines) + "\n")
    sh = (OUT / "START-HERE.md").read_text()
    sh = sh.replace("the MCP Server Kit, version 1.2.0", "the worklore kit, version 1.2.0")
    sh = re.sub(r"It holds \d+ stories\nabout building, testing and publishing an MCP server\.",
                f"It holds {sum(1 for c in corpus)} stories\nabout building with coding agents: MCP servers, libraries, agent harnesses and API integrations.", sh)
    sh = sh.replace("(design, auth, testing, operate, publish)", "(design, auth, testing, operate, publish, libraries, agents, integrations)")
    sh = sh.replace("A story is one developer's account of their own server", "A story is one developer's account of their own project")
    (OUT / "START-HERE.md").write_text(sh)
    inst = (OUT / "INSTALL.md").read_text()
    inst = re.sub(r"```\n.*?\n```", "```\n" + AGENTS_BLOCK + "\n```", inst, flags=re.S)
    inst = inst.replace("worklore-mcp-server-kit", FOLDER).replace("MCP Server Kit", "worklore kit")
    (OUT / "INSTALL.md").write_text(inst)
    (HERE / "agents-block.md").write_text(AGENTS_BLOCK + "\n")
    (HERE.parent / "mcp" / "corpus.json").write_text(json.dumps(corpus, ensure_ascii=False, indent=1))
    print(f"{len(corpus)} stories; kit at {OUT}")


def body_intro(body):
    body = re.sub(r"^#.*$", "", body, flags=re.M)
    return re.sub(r"\s+", " ", body).strip()


def entry(slug, md, api, tid):
    meta, body = bk.split_frontmatter(md)
    tags = meta.get("tags", api.get("tags", []))
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]
    return {"slug": slug, "test": tid, "title": api.get("title") or meta.get("title", slug),
            "summary": api.get("summary") or bk.first_sentence(body_intro(body), 300), "tags": tags,
            "stack": meta.get("stack"), "author": api.get("author", "yahhi"), "markdown": md}


if __name__ == "__main__":
    main()
