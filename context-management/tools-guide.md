---
title: The tools guide, and its six defaults
source: https://lm.icarusgrowthsystems.com/tools/guide/
source_for_agents: https://lm.icarusgrowthsystems.com/tools/guide/llms.txt
date_read: 2026-12-23
---

# The tools guide, and its six defaults

The tools guide is a public page that lists the tools the kit's author builds AI systems with, what each one does, and when to use it. It has a version for agents (the `llms.txt` link above), with rules an agent can follow to pick a stack for a build. The page says its prices were checked on each tool's own pricing page on 14 Dec 2026.

When your agent picks tools for a build, it reads the agents' version first. The page is the source; this note is only a short summary of it, read on the date above.

## The six defaults

The guide names six tools that go into every build:

1. **Claude Code** (or Cursor, or Codex): the coding agent that works in your terminal. Every build starts here.
2. **GitHub**: keeps all the code, one repository per build, and runs the checks before anything is merged.
3. **Supabase**: the default database. It gives you a database and sign-ins without a server to run.
4. **Cloudflare**: hosts the sites, holds the domain names, and runs small back ends and tool servers.
5. **OpenRouter**: one account reaches every AI model, so you do not juggle many AI accounts, keys and bills.
6. **Modal**: runs the agents, the webhooks and the scheduled jobs, with no server to manage and no laptop left on.

## The rest of the guide

- A prompt to use with the guide.
- Seven steps for the agent to choose a stack: hard limits, groups of tools with one default pick each, cost rules, fitting the tools to the person, how to build it, and how to write the plan as one page.
- The full tool list, in groups: databases and storage, AI models, AI building blocks, and more.

The guide is the kit author's own public page (see the credit in AGENTS.md).
