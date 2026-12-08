# Renovation Specialists (`v2.1.0` — Portable Multi-Surface Trade Suites, Playbooks & Stdlib Calculators)

A **100% project-agnostic, zero-MCP-required** residential renovation specialist suite (`Ring-1` core):
- **`8` General Trade Suites -> `22` Subspecializations** (`suites/catalog/*.suite.json` + `suites/research/*.research.json`)
- **`73` Preloaded Renovation, Trade, Code, Millwork & PM Skills** (`skills/<slug>/SKILL.md` + `references/*.md` craft playbooks)
- **`19+` Deterministic Python 3.9+ Standard-Library `--json` Calculators** (`skills/<slug>/scripts/*.py` — CEC box fill, plumbing DWV slope, HVAC vent pitch, joist bore/notch, tile story-pole sliver, moulding stick yield, Murphy door swing & makeup air, subfloor buildup, appliance clearance checks)
- **`69` Specialist Agent Profiles** (`agents/*.md` and `.codex/agents/*.toml`)

Works standalone for **any user on any renovation project** with zero private server or MCP connection required. To attach project-specific specs, mount a separate `project-context/` overlay (or connect Google Drive / Todoist in ChatGPT).

## Where the skills come from

The working source for these skills is `tisa-a11y/master-library` (owner's choice, 2026-12-08, "for now"). This repository is a derived, project-neutral copy refreshed from it. Skills whose master copy still carries project-specific details are held at their last neutral version here until a neutral copy exists: renovation-todoist-pm, renovation-inventory-and-accounting, renovation-governing-docs, renovation-production, specialist-consultation, appliance-install-crosscheck, construction-estimating, field-tool-kits, general-contractor, magicplan-live-plan-setup, renovation-documentation, renovation-status-rollup, scan-to-plan-merge, trade-tile. Edit skills in master-library, not here.

## Quick Install Across Surfaces

### 1. ChatGPT (`chatgpt.com` Web, iOS, or Desktop — No MCP Required)
1. Download [`dist/Renovation-Specialists-Core-v2.1.0.zip`](dist/Renovation-Specialists-Core-v2.1.0.zip) (current). The previously issued [`v2.0.0`](dist/Renovation-Specialists-Core-v2.0.0.zip) stays available unchanged.
2. Open `https://chatgpt.com/plugins`, click **`Add`** (top right) -> upload the `.zip` (or attach it in **Plugin Creator** and say *"Save this plugin"*), then click **`+`** to install. *(Pure Agent Plugins 1.0 archive with zero `mcp.json` — installs on Web, iPhone, and Desktop without a Desktop-only lock.)*

### 2. OpenAI Codex CLI / Codex App
```bash
git clone https://github.com/tisa-a11y/renovation-specialists.git
codex plugin marketplace add https://github.com/tisa-a11y/renovation-specialists.git --ref main
```

### 3. Claude (`claude.ai` / Claude Code) & Google Antigravity
- **Claude:** Add GitHub marketplace `tisa-a11y/renovation-specialists` or run `claude --plugin-dir ./renovation-specialists`.
- **Antigravity:** Link or install `.antigravity-plugin/plugin.json` into workspace `.agents/` or plugins directory.

## Verify Zero Project Leakage & All Stdlib Calculators
```bash
python3 tools/validate_ring1.py
```
