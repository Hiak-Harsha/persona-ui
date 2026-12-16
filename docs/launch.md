# PERSONA UI — Hosted Demo & Launch Kit

## 1. Deploy Hosted Guest Sandbox (Zero-Setup Demo)

### Backend (Render)
1. Push to `Hiak-Harsha/persona-ui` (already includes `render.yaml`).
2. On [Render](https://dashboard.render.com/), choose **New → Blueprint** and select `Hiak-Harsha/persona-ui`.
3. Once live, copy your backend URL (e.g., `https://persona-ui-api.onrender.com`).

### Frontend (Vercel)
1. On [Vercel](https://vercel.com/new), import `Hiak-Harsha/persona-ui` with **Root Directory** = `frontend`.
2. Add environment variable:
   - `NEXT_PUBLIC_API_URL=https://persona-ui-api.onrender.com/api/v1`
3. Deploy. Update `CORS_ORIGINS` on Render to your Vercel URL.
4. Visitors can click **Try Isolated Guest Sandbox (No Signup)** immediately.

---

## 2. Launch Copy

### Show HN
**Title:** `Show HN: PERSONA UI – Personal Design Contracts & Preference Learning for AI Coding Agents (MCP + PyPI)`

**Body:**
> Every time you ask an AI coding agent to build a UI, it defaults to generic dark cards, random gradients, and repetitive layouts—and forgets your preferences on the next repo.
>
> **PERSONA UI** separates *Personal Design Intelligence* (your visual, UX, and accessibility preferences) from *Project Context Intelligence* (what a `developer_tool` vs. `ai_research` vs. `portfolio` needs), and outputs a portable **Personal Design Contract** (tokens, CSS variables, Tailwind config, Vue/Svelte/React shells, Figma Variables, and WCAG/anti-slop rules).
>
> - **PyPI**: `pip install persona-ui` (`persona-ui` CLI + `persona-ui-mcp` stdio server)
> - **Preference Studio**: Multi-option Bradley-Terry calibration across 10+ visual, UX, motion, and accessibility dimensions
> - **Local-first**: Supports local Ollama + deterministic fallbacks
> - **Repo**: https://github.com/Hiak-Harsha/persona-ui

### r/LocalLLaMA
**Title:** `Open-source, local-first UI/UX preference engine with Ollama + MCP (stop coding agents from generating generic AI slop)`

### X / Twitter
> Tired of AI coding agents generating the same purple-gradient card soup on every project?
>
> Built **PERSONA UI** (`pip install persona-ui`) — an open-source Personal Design Intelligence & MCP server that learns your visual + UX preferences, adapts to project context, and enforces WCAG + anti-slop contracts.
>
> https://github.com/Hiak-Harsha/persona-ui
