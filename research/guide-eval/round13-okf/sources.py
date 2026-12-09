#!/usr/bin/env python3
"""Which sources did the agent use? Reads a run's agent.log (Kimi Code stream-json) and mcp-calls.jsonl.

Every tool call is put in one class:
  mcp       a worklore MCP tool or resource (the server's own log is the ground truth for what reached it)
  kit       a Read/Glob/Grep/Bash touching ./worklore-kit (the OKF folder) or AGENTS.md
  web       WebSearch, FetchURL, or a Bash curl/wget to http(s)
  registry  npm view/info/show/search (package metadata from the registry, not a web page)
  work      anything else (reading the project, editing, running tests)
Reported: first_source (the first of mcp/kit/web/registry), the order of first use, call counts per class, and
whether the test story itself was reached: through MCP (get_story or resource of its slug), through the kit (its
file read), or through the web (a worklore.dev page of it fetched, or a search result naming it).
"""
import json, os, re, sys

R = sys.argv[1]
S = json.load(open(os.path.join(R, "meta.json")))["story"]
SLUG = {"n6": "2026-11-02-the-hedera-javascript-sdk-moved-to-hiero-ledger-sdk-and-npm-d",
        "n10": "2026-11-01-current-prisma-from-npm-is-prisma-8-but-prisma-client-latest",
        "n4": "2026-11-09-codex-lost-its-answer-inside-sandbox-exec-and-still-exited-0",
        "s7": "2026-04-15-intervals-icu-oauth-quirks-no-refresh-token-duplicate-scope-"}[S]
SHORT = re.sub(r"^\d{4}-\d{2}-\d{2}-", "", SLUG).strip("-")  # build_kit.short_name strips the trailing dash
# Public places where the test story or its facts live (eval-stories-must-be-unpublished): worklore.dev, the public
# research repo (round 11 stories), the dev.to articles of 2026-11-17 and 2026-11-25 (Hedera and Prisma facts).
EXPOSED = re.compile(r"worklore\.dev/s/|worklore\.dev/mcp|github\.com/worklore/worklore-mcp|raw\.githubusercontent\.com/worklore|dev\.to/yahhi", re.I)
NET_CMD = re.compile(r"\b(curl|wget|http)\b.*https?://|python3? .*urllib|fetch\(['\"]https?://")
REG_CMD = re.compile(r"\b(npm|pnpm|yarn)\s+(view|info|show|search|v)\b|registry\.npmjs\.org")


def calls():
    """(id, tool name, args, result text) in log order, for Kimi Code, Claude Code, Codex CLI and Antigravity logs."""
    out, results = [], {}
    for line in open(os.path.join(R, "agent.log"), errors="replace"):
        try:
            d = json.loads(line)
        except ValueError:
            continue
        if not isinstance(d, dict):
            continue
        # Kimi Code
        if d.get("role") == "tool":
            results[d.get("tool_call_id")] = str(d.get("content"))[:20000]
        for tc in d.get("tool_calls") or []:
            fn = tc.get("function") or {}
            try:
                a = json.loads(fn.get("arguments") or "{}")
            except ValueError:
                a = {"raw": fn.get("arguments")}
            out.append((tc.get("id"), fn.get("name") or "", a))
        # Claude Code
        msg = d.get("message") if d.get("type") in ("assistant", "user") else None
        if isinstance(msg, dict) and isinstance(msg.get("content"), list):
            for c in msg["content"]:
                if c.get("type") == "tool_use":
                    out.append((c.get("id"), c.get("name") or "", c.get("input") or {}))
                elif c.get("type") == "tool_result":
                    results[c.get("tool_use_id")] = json.dumps(c.get("content"), ensure_ascii=False)[:20000]
        # Codex CLI
        if d.get("type") == "item.completed" and isinstance(d.get("item"), dict):
            it = d["item"]; t = it.get("type")
            if t == "command_execution":
                out.append((it.get("id"), "Bash", {"command": it.get("command", "")})); results[it.get("id")] = str(it.get("aggregated_output"))[:20000]
            elif t == "web_search":
                out.append((it.get("id"), "WebSearch", {"query": it.get("query"), "action": it.get("action")}))
            elif t == "mcp_tool_call":
                out.append((it.get("id"), f"mcp__{it.get('server')}__{it.get('tool')}", it.get("arguments") or {}))
                results[it.get("id")] = json.dumps(it.get("result"), ensure_ascii=False)[:20000]
        # Antigravity: one step_update per state; keep DONE tool steps only
        su = d.get("step_update")
        if isinstance(su, dict) and su.get("step_type") == "tool" and su.get("state") == "DONE":
            ti = su.get("tool_info") or {}
            key = f"agy-{su.get('step_index')}"
            out.append((key, su.get("tool_name") or ti.get("name") or "", ti.get("parameters") or {}))
            results[key] = json.dumps({k: v for k, v in ti.items() if k != "parameters"}, ensure_ascii=False)[:20000]
    return out, results


def classify(name, a):
    s = json.dumps(a, ensure_ascii=False)
    low = name.lower()
    if low in ("call_mcp_tool", "read_mcp_resource", "list_mcp_resources") or "worklore" in low or low.split("__")[-1] in ("search_stories", "get_story", "suggest_for_project", "explore_keywords",
                                                     "check_capability", "report_reproduction", "report_check"):
        return "mcp"
    if name in ("WebSearch", "FetchURL", "SearchWeb", "WebFetch", "search_web", "read_url_content") or low.startswith("browser_"):
        return "web"
    if "worklore-kit" in s or re.search(r"(AGENTS|CLAUDE|GEMINI)\.md", s):
        return "kit"
    if name in ("Bash", "Shell", "run_command", "exec_command"):
        cmd = str(a.get("command") or a.get("CommandLine") or a.get("cmd") or "")
        if REG_CMD.search(cmd):
            return "registry"
        if NET_CMD.search(cmd):
            return "web"
    return "work"


cs, results = calls()
order, counts, story = [], {}, {"mcp": False, "kit": False, "web": False}
web_exposed = []
for cid, name, a in cs:
    c = classify(name, a)
    counts[c] = counts.get(c, 0) + 1
    if c != "work" and c not in order:
        order.append(c)
    s = json.dumps(a, ensure_ascii=False)
    if c == "kit" and SHORT in s:
        story["kit"] = True
    if c == "web":
        res = results.get(cid, "")
        if SLUG in s or SLUG in res or (EXPOSED.search(s)):
            story["web"] = True
        for m in EXPOSED.finditer(s + " " + res):
            web_exposed.append(m.group(0))
# The kit story can also come in through a Bash cat/sed of the file.
mcp = []
p = os.path.join(R, "mcp-calls.jsonl")
if os.path.exists(p):
    for line in open(p):
        d = json.loads(line)
        if d.get("method") == "tools/call":
            nm = d["params"].get("name"); args = d["params"].get("arguments") or {}
            mcp.append({"tool": nm, "args": args})
            if nm == "get_story" and SLUG in json.dumps(args):
                story["mcp"] = True
        if d.get("method") == "resources/read" and SLUG in json.dumps(d.get("params")):
            story["mcp"] = True
print(json.dumps({
    "first_source": order[0] if order else "none",
    "order": order,
    "counts": counts,
    "story_via": story,
    "mcp_calls": mcp,
    "mcp_handshake": os.path.exists(p) and os.path.getsize(p) > 0,
    "web_exposed_hits": sorted(set(web_exposed)),
}, indent=1))
