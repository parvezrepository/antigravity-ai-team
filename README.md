# Antigravity AI Engineering & Research Setup

A lightweight, **cross-platform (Windows & Linux/macOS)** bootstrap repository that turns Antigravity into a full AI engineering and academic research team without redistributing third-party source files.

Instead of vendoring 2,400+ external files, this repo contains only your personal rules (`GEMINI.md`), MCP configuration (`mcp_config.json`), a one-page cheat sheet (`SKILLS_CHEATSHEET.md`), and a declarative `skills-manifest.json` that pulls curated skills directly from their official upstream GitHub repositories.

---

## What Gets Installed

- **134 Curated Skills** into `~/.gemini/config/skills/`:
  - **Software Engineering & Planning**: `addyosmani/agent-skills` (25), `obra/superpowers` (15), `OthmanAdi/planning-with-files` (1)
  - **UI/UX, React & Next.js**: `pbakaus/impeccable` (1), `nextlevelbuilder/ui-ux-pro-max-skill` (7), `vercel-labs/agent-skills` (9), `vercel/next.js` (6)
  - **Browser, CLI & Docs/Search**: `ChromeDevTools/chrome-devtools-mcp` (8), `microsoft/playwright-cli` (1), `tobi/qmd` (1), `upstash/context7` (3), `exa-labs/exa-mcp-server` (2)
  - **Gemini & ADK**: `google-gemini/gemini-skills` (4), `google/agents-cli` (7), `genkit-ai/genkit` (2)
  - **Core Stack (`sickn33/agentic-awesome-skills`)**: 26 curated Python/FastAPI/TS/Node/SQL/AI/Architecture skills
  - **Academic Research & Paper Writing**: `Master-cai/Research-Paper-Writing-Skills` (1), `HKUSTDial/Supervisor-Skills` (10), `Imbad0202/academic-research-skills` (5 core skills)
- **EGM Plugin** (`google/elephant-goldfish-model` — 8 skills + 10 agents) into `~/.gemini/config/plugins/egm/`
- **3 Keyless MCP Servers** merged into `~/.gemini/config/mcp_config.json`:
  - `context7` (`npx -y @upstash/context7-mcp`)
  - `chrome-devtools` (`npx -y chrome-devtools-mcp@latest`)
  - `exa` (`https://mcp.exa.ai/mcp?client=agent-plugin`)
- **Smart Auto-Router** in `~/.gemini/GEMINI.md` so Antigravity automatically discovers and reads the right skill without you memorizing skill names.

---

## Prerequisites

1. **Git** and **Python 3.9+**
2. **Node.js & npm/npx** (for `context7` and `chrome-devtools` MCP servers)
3. **Google Chrome / Chromium** (for `chrome-devtools` MCP)
4. **Antigravity** installed and signed in

---

## Quick Start

### Windows
```powershell
git clone https://github.com/parvezrepository/antigravity-ai-team.git
cd antigravity-ai-team
.\setup.ps1
```
*(Or double-click `setup.bat`.)*

### Linux / macOS
```bash
git clone https://github.com/parvezrepository/antigravity-ai-team.git
cd antigravity-ai-team
chmod +x setup.sh
./setup.sh
```

Then restart Antigravity or open a new chat session.

> **Test safely without modifying `~/.gemini`:**
> `python scripts/bootstrap.py --target ./test-gemini`

---

## Optional Add-ons (Not Auto-Enabled)

- **Tavily MCP (`tavily-ai/tavily-mcp`)**: Requires your personal `TAVILY_API_KEY`.
- **Serena MCP (`oraios/serena`)**: Requires `uv` / `uvx` installed locally.
- **Playwright CLI / QMD CLI**: Install globally via `npm install -g @playwright/cli` or `npm install -g @tobilu/qmd` when needed.

---

## Upstream Credits & Licenses

All third-party skills and plugins belong to their respective authors and remain under their original licenses (`MIT`, `Apache-2.0`, `CC-BY-NC-SA-4.0`, `CC BY-NC 4.0`):

- [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills)
- [obra/superpowers](https://github.com/obra/superpowers)
- [pbakaus/impeccable](https://github.com/pbakaus/impeccable)
- [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)
- [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills)
- [vercel/next.js](https://github.com/vercel/next.js)
- [microsoft/playwright-cli](https://github.com/microsoft/playwright-cli)
- [ChromeDevTools/chrome-devtools-mcp](https://github.com/ChromeDevTools/chrome-devtools-mcp)
- [OthmanAdi/planning-with-files](https://github.com/OthmanAdi/planning-with-files)
- [tobi/qmd](https://github.com/tobi/qmd)
- [upstash/context7](https://github.com/upstash/context7)
- [exa-labs/exa-mcp-server](https://github.com/exa-labs/exa-mcp-server)
- [google-gemini/gemini-skills](https://github.com/google-gemini/gemini-skills)
- [google/agents-cli](https://github.com/google/agents-cli)
- [genkit-ai/genkit](https://github.com/genkit-ai/genkit)
- [google/elephant-goldfish-model](https://github.com/google/elephant-goldfish-model)
- [Master-cai/Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills)
- [HKUSTDial/Supervisor-Skills](https://github.com/HKUSTDial/Supervisor-Skills)
- [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills)
- [sickn33/agentic-awesome-skills](https://github.com/sickn33/agentic-awesome-skills)
