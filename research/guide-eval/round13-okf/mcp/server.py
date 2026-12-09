#!/usr/bin/env python3
"""Local stand-in for the worklore MCP server (stdio), round 13.

What the agent sees is production's: initialize (instructions), tools/list, resources and templates were captured
from https://worklore.dev/mcp on 2026-12-08 (init.json, tools.json, ...) and are served verbatim. Only the data is
local: corpus.json holds the same 28 stories as the OKF folder (kit/worklore-kit), so the three private test stories
are found the way a signed-in author finds their own private stories. Write tools answer as production does
without a sign-in.

Every request is appended to $OKF_MCP_LOG (jsonl) for the source classifier.
"""
import json, os, re, sys, time

D = os.path.dirname(os.path.abspath(__file__))
J = lambda f: json.load(open(os.path.join(D, f)))
INIT = J("init.json")["result"]
TOOLS = J("tools.json")["result"]["tools"]
GET = J("get.json")["result"]["structuredContent"]
GUIDE = J("guide.json")["result"]["contents"]
RES = J("resources_list.json")["result"]
TPL = J("resources_templates_list.json")["result"]
CORPUS = J("corpus.json")
BY_SLUG = {c["slug"]: c for c in CORPUS}
ABOUT = ("Tier is a CAPABILITY (blast-radius) disclosure, not a safety verdict: higher just means look closer. "
         "Run check_capability on the live files before applying a story.")
LOG = os.environ.get("OKF_MCP_LOG")
STOP = set("a an the and or of to in on for with from by is are be it this that my your our how what why when do does "
           "i we you not no at as into using use add new current version".split())


def log(rec):
    if LOG:
        with open(LOG, "a") as f:
            f.write(json.dumps({"t": round(time.time(), 3), **rec}, ensure_ascii=False) + "\n")


def words(s):
    return [w for w in re.findall(r"[a-z0-9@/._-]+", (s or "").lower()) if len(w) > 1 and w not in STOP]


def search(q, limit=5):
    qs = set(words(q))
    if not qs:
        return []
    scored = []
    for c in CORPUS:
        title, tags, summ, body = c["title"].lower(), " ".join(c["tags"]).lower(), c["summary"].lower(), c["markdown"].lower()
        s = sum(3 * (w in title) + 2 * (w in tags) + 1 * (w in summ) + 0.5 * (w in body) for w in qs)
        if s > 0:
            scored.append((s, c))
    scored.sort(key=lambda x: -x[0])
    if not scored:
        return []
    top = scored[0][0]
    return [c for s, c in scored if s >= max(2, 0.5 * top)][:limit]


def card(c):
    return {"slug": c["slug"], "title": c["title"], "summary": c["summary"], "tags": c["tags"], "stack": c.get("stack"),
            "tier": "T0", "capability": "T0 · inert — touches nothing"}


def ok(obj):
    return {"content": [{"type": "text", "text": json.dumps(obj, ensure_ascii=False, indent=2)}], "structuredContent": obj}


def err(msg):
    return {"content": [{"type": "text", "text": msg}], "isError": True}


def call(name, a):
    if name == "search_stories":
        q = " ".join(str(a.get(k, "")) for k in ("query", "tag", "stack"))
        hits = search(q, int(a.get("limit", 5) or 5))
        return ok({"query": a.get("query", ""), "count": len(hits), "stories": [card(c) for c in hits], "about_tiers": ABOUT})
    if name == "suggest_for_project":
        hits = search(a.get("context", ""))
        return ok({"count": len(hits), "stories": [card(c) for c in hits], "about_tiers": ABOUT})
    if name == "get_story":
        c = BY_SLUG.get(a.get("slug", "").strip().strip("/").split("/")[-1])
        if not c:
            return err(f"story not found: {a.get('slug')}")
        out = dict(GET)
        out.update(slug=c["slug"], title=c["title"], markdown=c["markdown"])
        return ok(out)
    if name == "explore_keywords":
        counts = {}
        for c in CORPUS:
            for t in c["tags"]:
                counts[t] = counts.get(t, 0) + 1
        kw = a.get("keyword")
        if kw:
            hits = [card(c) for c in CORPUS if kw in c["tags"]]
            return ok({"keyword": kw, "count": len(hits), "stories": hits})
        return ok({"keywords": [{"keyword": k, "count": v} for k, v in sorted(counts.items(), key=lambda x: -x[1])]})
    if name == "check_capability":
        return ok({"tier": "T0", "tier_label": "Inert — no scanned capability strings; instructional text only",
                   "endpoints": [], "findings": [], "behavioral": []})
    if name == "send_feedback":
        return ok({"ok": True, "message": "Thanks: the maintainers read every report."})
    return err("authentication required: sign in to worklore (OAuth) to use this tool.")


def handle(m):
    meth, mid, p = m.get("method"), m.get("id"), m.get("params") or {}
    if meth == "initialize":
        r = dict(INIT)
        r["protocolVersion"] = p.get("protocolVersion", r["protocolVersion"])
        return r
    if meth == "tools/list":
        return {"tools": TOOLS}
    if meth == "resources/list":
        return RES
    if meth == "resources/templates/list":
        return TPL
    if meth == "resources/read":
        uri = p.get("uri", "")
        if uri == "worklore://guide":
            return {"contents": GUIDE}
        c = BY_SLUG.get(uri.rsplit("/", 1)[-1])
        if c:
            return {"contents": [{"uri": uri, "mimeType": "text/markdown", "text": c["markdown"]}]}
        raise KeyError(uri)
    if meth == "prompts/list":
        return {"prompts": []}
    if meth == "ping":
        return {}
    if meth == "tools/call":
        return call(p.get("name", ""), p.get("arguments") or {})
    raise NotImplementedError(meth)


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            m = json.loads(line)
        except ValueError:
            continue
        log({"method": m.get("method"), "params": m.get("params")})
        if "id" not in m:
            continue  # notification
        try:
            res = {"jsonrpc": "2.0", "id": m["id"], "result": handle(m)}
            if m.get("method") == "tools/call":
                log({"result_for": m["params"].get("name"), "text": res["result"]["content"][0]["text"][:400]})
        except Exception as e:  # noqa: BLE001
            res = {"jsonrpc": "2.0", "id": m["id"], "error": {"code": -32601, "message": f"{type(e).__name__}: {e}"}}
        sys.stdout.write(json.dumps(res, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
