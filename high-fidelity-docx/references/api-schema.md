# High-Fidelity Document Compilation Engine — Wire Reference (`v3.1.0`)

- **Base URL:** `https://ast-document-engine-api.onrender.com`
- **Interactive OpenAPI / Swagger UI:** `https://ast-document-engine-api.onrender.com/docs`
- **Zero-Retention Privacy Spec (Protocol CS-1):** `https://gman-hu.github.io/high-fidelity-docx-showcase/privacy.html`
- **Key Minting & Pricing Portal:** `https://gman-hu.github.io/high-fidelity-docx-showcase/#pricing`

## 1. `POST /v1/compile` (Markdown / LaTeX / Multi-Envelope Stream -> `.docx`)

Authenticates via `Authorization: Bearer <HFDCE_API_KEY>` with `Content-Type: application/json; charset=utf-8`.

### Request JSON Fields

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `markdown_payload` | `string` | *(required)* | Raw Markdown, LaTeX (`$...$`, `$$...$$`), HTML inline spans, Mermaid fences, or stitched JSON text. |
| `template_preset` | `string \| null` | `null` | Domain container when `template_base64` is null: `"auto"`, `"executive_brief"`, `"academic_journal"`, `"creative_production_bible"`, `"financial_executive_audit"`, or `"technical_rfc_runbook"`. |
| `template_base64` | `string \| null` | `null` | Optional Base64-encoded corporate `.docx` template preserving headers, footers, margins, and styles. |
| `template_mode` | `string` | `"governed_inject"` | `"governed_inject"` (injects above `<w:sectPr>`) or `"clone_style"`. |
| `use_default_template_fallback` | `boolean` | `false` | Generates an unbranded A4 base container when both `template_base64` and `template_preset` are omitted. |
| `delivery_mode` | `string` | `"auto"` | `"auto"` (`< 4.5 MB` inline Base64; `> 4.5 MB` 5-min ephemeral S3 URL), `"base64"`, or `"presigned_url"`. |
| `visual_healing_mode` | `string` | `"governed_placeholder"` | `"governed_placeholder"` (strict local RAM fallback, zero external AI calls), `"schematic_svg"`, or `"generative_reconstruct"`. |
| `metadata_tags` | `string[] \| null` | `null` | Optional keywords injected into `docProps/core.xml` (`<cp:keywords>`). |

### Minimal Raw JSON Wire Payload (When Neither Python Nor `jq` Is Installed)

Ensure newlines (`\n`), double quotes (`\"`), and LaTeX backslashes (`\\frac`, `\\nabla`) inside `markdown_payload` are properly JSON-escaped before sending:

```json
{
  "markdown_payload": "# Q4 Architecture Audit\n\nNet latency obeys $L = \\frac{N}{R}$ across all worker nodes.\n",
  "template_preset": "technical_rfc_runbook",
  "delivery_mode": "auto",
  "visual_healing_mode": "governed_placeholder",
  "metadata_tags": ["RFC", "Q4-Audit"]
}
```

### Response JSON Fields

| Field | Type | Description |
| :--- | :--- | :--- |
| `compiled_docx_base64` | `string \| null` | Base64-encoded `.docx` binary when delivered inline (`< 4.5 MB`). |
| `presigned_url` | `string \| null` | Auto-deleting 5-minute S3 pre-signed HTTPS URL when binary exceeds `4.5 MB` (fetch via plain `GET` without forwarding your `Authorization` header). |
| `expires_in_seconds` | `integer \| null` | TTL in seconds (`300`) when `presigned_url` is returned. |
| `filename` | `string` | Auto-slugified `.docx` filename derived from the primary H1 heading. |
| `warnings` | `string[]` | Non-fatal notices (including Sandbox watermark notice on `hf_sandbox_` keys). |

### Response Telemetry Headers

- `X-AST-Compile-Ms`: End-to-end in-memory compilation latency in milliseconds (`13-15 ms` typical text/math/table compile).
- `X-AST-Kernel`: Active lexer/scanner kernel (`rust-pyo3`).
- `X-Template-Preset-Selected`: Domain preset selected by deterministic classifier or request parameter.
- `X-AST-Conservation-Score`: Semantic token conservation ratio (`0.0 - 1.0`).
- `X-AST-Visuals-Healed`: Count of broken or non-standard visual assets normalized during compilation.
- `X-API-Tier` & `X-Quota-Remaining`: Active key tier (`sandbox`, `startup`, `scale`) and remaining monthly compilations.

## 2. Bidirectional Machine Endpoints (`/v1/compile-ast` & `/v1/decompile-ast`)

- `POST /v1/compile-ast`: Accepts a pre-typed `DocumentNode` or `SemanticDocumentNode` JSON tree (`ast_payload`) plus an optional `media_manifest` (`{"mem://<blake2b>": "<base64>"}`) for zero-delimiter-ambiguity agent compilation.
- `POST /v1/decompile-ast`: Reverse-compiles an existing `.docx` (`{"docx_base64": "...", "include_media_manifest": true}`) back into a typed `SemanticDocumentNode` JSON tree with `extracted_title` and `conservation_score`.

## 3. Deterministic Error & Security Contracts

- **HTTP 400 (`MissingTemplate`):** Returned if `template_base64` is omitted while `template_preset` is null and `use_default_template_fallback` is `false`. Fix by setting `"template_preset": "auto"` or providing a Base64 `.docx` template.
- **HTTP 422 Security Firewalls:** Deterministically rejects ZIP decompression bombs, macro-enabled `vbaProject.bin` archives, XXE (`<!DOCTYPE` / `<!ENTITY`), DDE field formulas (`DDE`, `DDEAUTO`, `INCLUDETEXT`), and non-global SSRF media URLs (`< 1 ms` `ipaddress.is_global`).