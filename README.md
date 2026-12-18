# High-Fidelity Word (`.docx`) Agent Skill (`SKILL.md`)

Open-standard **Agent Skill (`SKILL.md`)** teaching **Claude Code**, **Cursor**, **Antigravity CLI (Gemini CLI)**, **OpenAI Codex CLI**, and **GitHub Copilot** how to compile chaotic Markdown, native `<m:oMath>` LaTeX equations, wide 9-to-12 column financial tables, syntax-highlighted code blocks, and Mermaid/SVG diagrams into governed Microsoft Word (`.docx`) deliverables.

Powered by the stateless **High-Fidelity Document Compilation Engine (`v3.1.0`)** running 5 GIL-free Rust PyO3 (`abi3-py312`) kernels in ephemeral `io.BytesIO` RAM (`13-15 ms` compile time, zero persistent document storage).

- **Visual Before/After `.docx` Proofs & 15-Second Free Sandbox Key:** [gman-hu.github.io/high-fidelity-docx-showcase](https://gman-hu.github.io/high-fidelity-docx-showcase/)
- **Interactive OpenAPI / Swagger Console:** [ast-document-engine-api.onrender.com/docs](https://ast-document-engine-api.onrender.com/docs)
- **Zero-Retention Privacy Spec (Protocol CS-1):** [gman-hu.github.io/high-fidelity-docx-showcase/privacy.html](https://gman-hu.github.io/high-fidelity-docx-showcase/privacy.html)
- **Official n8n Workflow Template (`#24768`):** [n8n.io/workflows/24768](https://n8n.io/workflows/24768)

---

## Why Coding Agents Need an OOXML Compiler

AI coding assistants draft thorough technical RFCs, security audits, legal NDAs, financial ledgers, and STEM papers, yet raw `.md` files break formatting when pasted into Microsoft Word for redlining or executive review:

- **Native Word Equations (`<m:oMath>`):** Raw `$...$` and `$$...$$` LaTeX lowers directly into editable Word OMML equations rather than flat raster images.
- **2D Geometric Table Scaling & Auto-Landscape Islands:** Wide 9+ column audit tables expand automatically from `9,026` portrait twips into isolated `15,398`-twip Landscape `<w:sectPr>` pages without crushing columns or overwriting corporate headers and footers.
- **VS Code Dark+ Code & Native Diagrams:** Fenced code compiles into per-line `<w:p>` blocks that paginate cleanly across page breaks, while `mermaid` blocks render into native `<w:drawing>` figures.
- **Zero Local Binary Dependencies:** Uses a pure Python 3.9+ standard-library helper (`scripts/compile_docx.py`)—no local Pandoc, LibreOffice, Chromium/Puppeteer, or `pip install` packages required.

---

## 1. Get an API Key (15 Seconds, No Card Required)

1. Mint a free **Sandbox Key** (`hf_sandbox_...`, **100 docs/month**, full engine capabilities with a page-footer watermark) at **[gman-hu.github.io/high-fidelity-docx-showcase/#pricing](https://gman-hu.github.io/high-fidelity-docx-showcase/#pricing)**.
2. Export `HFDCE_API_KEY` in your shell profile:

```bash
# macOS / Linux (bash / zsh)
export HFDCE_API_KEY="hf_sandbox_your_key_here"
```

```powershell
# Windows PowerShell
$env:HFDCE_API_KEY = "hf_sandbox_your_key_here"
```

*(When moving to watermark-free client or executive deliverables, swap in a `$19/mo` **Startup** or `$49/mo` **Scale** key from the same portal with zero code changes.)*

---

## 2. Install Across Your AI Coding Agents

Clone this repository once and copy `high-fidelity-docx/` into your agent's global or project skill directory:

```bash
git clone https://github.com/Gman-hu/high-fidelity-docx-skill.git
```

| AI Coding Agent | Global Install Path (All Projects) | Project-Scoped Install Path |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude/skills/high-fidelity-docx/` | `.claude/skills/high-fidelity-docx/` |
| **Antigravity CLI / Gemini CLI** | `~/.gemini/skills/high-fidelity-docx/` | `.agents/skills/high-fidelity-docx/` |
| **Cursor** | `~/.cursor/skills/high-fidelity-docx/` | `.cursor/skills/high-fidelity-docx/` |
| **OpenAI Codex CLI** | `~/.agents/skills/high-fidelity-docx/` | `.agents/skills/high-fidelity-docx/` |
| **GitHub Copilot (VS Code)** | `~/.copilot/skills/high-fidelity-docx/` | `.github/skills/high-fidelity-docx/` |

### One-Line Global Install (macOS / Linux)

```bash
# Claude Code
mkdir -p ~/.claude/skills && cp -R high-fidelity-docx-skill/high-fidelity-docx ~/.claude/skills/

# Antigravity CLI / Gemini CLI
mkdir -p ~/.gemini/skills && cp -R high-fidelity-docx-skill/high-fidelity-docx ~/.gemini/skills/

# Cursor
mkdir -p ~/.cursor/skills && cp -R high-fidelity-docx-skill/high-fidelity-docx ~/.cursor/skills/
```

### One-Line Global Install (Windows PowerShell)

```powershell
# Claude Code
New-Item -ItemType Directory -Path "$HOME\.claude\skills" -Force | Out-Null
Copy-Item -Recurse -Force ".\high-fidelity-docx-skill\high-fidelity-docx" "$HOME\.claude\skills\"

# Antigravity CLI / Gemini CLI
New-Item -ItemType Directory -Path "$HOME\.gemini\skills" -Force | Out-Null
Copy-Item -Recurse -Force ".\high-fidelity-docx-skill\high-fidelity-docx" "$HOME\.gemini\skills\"

# Cursor
New-Item -ItemType Directory -Path "$HOME\.cursor\skills" -Force | Out-Null
Copy-Item -Recurse -Force ".\high-fidelity-docx-skill\high-fidelity-docx" "$HOME\.cursor\skills\"
```

---

## 3. Trigger Prompts & Direct CLI Usage

Once installed, invoke `/high-fidelity-docx` directly or prompt your agent naturally:

- *"Synthesize this repository's authentication flow with a Mermaid sequence diagram and compile it into a Word `.docx` RFC."*
- *"Draft a 9-column Q4 multi-currency SOX variance audit table with LaTeX variance formulas and export it to `./Q4_Audit.docx` using the financial audit preset."*
- *"Compile `docs/security_review.md` into our branded `./corp_template.docx` letterhead."*

You can also invoke the standalone helper script directly from any terminal (`python3` on macOS/Linux, `python` on Windows):

```bash
# Verify live engine health (no API key needed)
python3 high-fidelity-docx/scripts/compile_docx.py --check-health

# Compile a Markdown draft using a built-in domain preset
python3 high-fidelity-docx/scripts/compile_docx.py draft.md --preset executive_brief --out ./report.docx
```

## License

MIT — see [LICENSE](./LICENSE).