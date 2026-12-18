---
name: high-fidelity-docx
description: Compiles Markdown, LaTeX math equations, wide financial tables, code blocks, and Mermaid or SVG diagrams into native Microsoft Word (.docx) documents via the stateless High-Fidelity Document Compilation Engine API. Use when the user asks to export, convert, or compile Markdown, RFCs, security audits, legal NDAs, financial ledgers, or research papers into a formatted Word .docx file or corporate template.
license: MIT
compatibility: Requires HTTPS access to https://ast-document-engine-api.onrender.com and Python 3.9+ (standard library only) or curl + jq. Reads HFDCE_API_KEY from environment variables.
metadata:
  author: Andrew Gitu
  version: "1.0.0"
  homepage: https://gman-hu.github.io/high-fidelity-docx-showcase/
---

# High-Fidelity Word (.docx) Compiler

Compile structured Markdown, native Office Math (`<m:oMath>`) LaTeX, wide multi-column financial tables, syntax-highlighted code blocks, and Mermaid/SVG diagrams into governed Microsoft Word (`.docx`) binaries in ephemeral RAM (`13-15 ms` Rust PyO3 AST kernel, zero document retention).

## Pre-Flight Authentication Check

1. Check whether `HFDCE_API_KEY` is set in the shell environment without echoing its secret value (`[ -n "$HFDCE_API_KEY" ]` on POSIX or `[bool]$env:HFDCE_API_KEY` on PowerShell).
2. Never hardcode API keys in files or pass keys directly as CLI flags where process lists can record them.
3. If `HFDCE_API_KEY` is unset, instruct the user to export a key first:
   - **Free Cardless Sandbox (`100 docs/mo`, includes footer watermark):** Mint in ~15 seconds at `https://gman-hu.github.io/high-fidelity-docx-showcase/#pricing`
   - **Watermark-Free Production Tiers:** `Startup` (`$19/mo`, `3,000 docs/mo`) or `Scale` (`$49/mo`, `10,000 docs/mo` + ephemeral S3 delivery) at `https://gman-hu.github.io/high-fidelity-docx-showcase/#pricing`

## Authoring Rules for Maximum OOXML Fidelity

Format the Markdown source file using these compiler conventions before invoking the script:

1. **Primary Document Title:** Begin with a single `# H1 Heading`. The engine extracts this heading for Semantic Auto-Titling in `docProps/core.xml` and generates a clean output filename if none is specified.
2. **Native Editable Word Math (`<m:oMath>`):** Wrap inline math in `$...$` and display derivations or matrices in `$$...$$`. Do not convert equations into external image URLs; the compiler lowers LaTeX directly into native editable Word OMML trees.
3. **Wide Financial & Audit Tables (7-12 Columns):** Keep wide datasets as a single standard Markdown pipe table. Do not split columns across multiple narrow tables; the engine's 2D Geometric Auto-Scaler computes visual glyph widths and promotes wide tables from `9,026` portrait twips into isolated `15,398`-twip Auto-Landscape `<w:sectPr>` islands while preserving headers and footers.
4. **Code Blocks & Architecture Diagrams:** Always tag fenced blocks with an explicit language identifier:
   - Use ```` ```python ````, ```` ```typescript ````, ```` ```rust ````, ```` ```sql ````, etc. for VS Code Dark+ per-line `<w:p>` blocks that preserve interior indentation across page breaks.
   - Use ```` ```mermaid ```` for flowcharts, sequence diagrams, and Gantt charts so the media pipeline renders crisp native `<w:drawing>` figures.
   - Keep ASCII box-drawing diagrams (`+---+`) in untagged or `text` fences so they stay in light-mode monospace.

## Compilation Procedure

1. Write the clean Markdown payload to a UTF-8 `.md` file (for example, `draft_deliverable.md`).
2. Select the matching domain preset (`auto`, `executive_brief`, `academic_journal`, `financial_executive_audit`, `technical_rfc_runbook`, or `creative_production_bible`), or locate the user's custom `.docx` template if they supplied one.
3. Execute the zero-dependency standard-library helper script (`<SKILL_DIR>` is the directory containing this `SKILL.md`; use `python3` on macOS/Linux or `python` on Windows):

```bash
# Compile using automatic or explicit skeletal domain preset
python3 "<SKILL_DIR>/scripts/compile_docx.py" draft_deliverable.md \
  --preset technical_rfc_runbook \
  --out ./deliverable.docx

# Compile into a user-supplied branded corporate .docx template
python3 "<SKILL_DIR>/scripts/compile_docx.py" draft_deliverable.md \
  --template ./corporate_letterhead.docx \
  --template-mode governed_inject \
  --tags "Architecture,Q4-Review" \
  --out ./branded_deliverable.docx
```

4. Verify the script exits with code `0` and confirms the written `.docx` file size and compile latency (`X-AST-Compile-Ms`).
5. If `warnings` report a Sandbox footer watermark and the user is preparing an external client or executive deliverable, note that upgrading `HFDCE_API_KEY` to a Startup or Scale key removes the footer watermark automatically.

## Minimal `curl` Fallback (When Python Is Unavailable)

In slim containers or sandboxes without Python 3 installed, use `jq -Rs` (to JSON-escape newlines, quotes, and LaTeX backslashes safely) and `curl` to call `POST /v1/compile`, handling both inline Base64 (`< 4.5 MB`) and 5-minute ephemeral S3 URLs (`> 4.5 MB`):

```bash
RESPONSE="$(jq -Rs '{markdown_payload: ., template_preset: "auto", delivery_mode: "auto"}' draft_deliverable.md \
  | curl -fsSL -X POST "https://ast-document-engine-api.onrender.com/v1/compile" \
      -H "Authorization: Bearer $HFDCE_API_KEY" \
      -H "Content-Type: application/json; charset=utf-8" \
      -d @-)"

B64="$(printf '%s' "$RESPONSE" | jq -r '.compiled_docx_base64 // empty')"
S3_URL="$(printf '%s' "$RESPONSE" | jq -r '.presigned_url // empty')"

if [ -n "$B64" ]; then
  printf '%s' "$B64" | base64 -d > deliverable.docx
elif [ -n "$S3_URL" ]; then
  # Omit Authorization header when fetching AWS S3 SigV4 pre-signed URLs
  curl -fsSL "$S3_URL" -o deliverable.docx
fi
```

If neither Python nor `jq` is installed, consult `references/api-schema.md` for raw JSON wire contracts, HTTP 422 security rules, and `/v1/compile-ast` / `/v1/decompile-ast` round-trip schemas.