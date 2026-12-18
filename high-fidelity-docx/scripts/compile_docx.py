#!/usr/bin/env python3
"""Zero-dependency CLI runner for the High-Fidelity Document Compilation Engine API."""

from __future__ import annotations

import argparse
import base64
import json
import os
import ssl
import sys
import urllib.error
import urllib.request
from pathlib import Path

DEFAULT_BASE_URL = "https://ast-document-engine-api.onrender.com"
SHOWCASE_URL = "https://gman-hu.github.io/high-fidelity-docx-showcase/#pricing"
USER_AGENT = "HFDCE-Agent-Skill/1.0.0 (+https://github.com/Gman-hu/high-fidelity-docx-skill)"
ALLOWED_SCHEMES = ("https://", "http://")

PRESETS = (
    "auto",
    "executive_brief",
    "academic_journal",
    "creative_production_bible",
    "financial_executive_audit",
    "technical_rfc_runbook",
)


def _validate_url(url: str) -> str:
    if not url.startswith(ALLOWED_SCHEMES):
        msg = f"Unsupported URL scheme in endpoint: {url}"
        raise ValueError(msg)
    return url


def check_health(base_url: str) -> int:
    url = _validate_url(f"{base_url.rstrip('/')}/health")
    ssl_ctx = ssl.create_default_context()
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=30, context=ssl_ctx) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        print(json.dumps(data, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Compile Markdown, LaTeX, tables, and diagrams into a native .docx binary."
    )
    parser.add_argument(
        "input",
        nargs="?",
        help="Path to input Markdown/text file, or '-' to read UTF-8 from stdin.",
    )
    parser.add_argument(
        "-o",
        "--out",
        help="Output .docx file path or target directory (defaults to engine auto-titled filename in current directory).",
    )
    parser.add_argument(
        "--preset",
        choices=PRESETS,
        default="auto",
        help="Built-in governed domain preset when no custom --template is supplied (default: auto).",
    )
    parser.add_argument(
        "--template",
        help="Optional path to a custom corporate .docx template file.",
    )
    parser.add_argument(
        "--template-mode",
        choices=("governed_inject", "clone_style"),
        default="governed_inject",
        help="Template injection mode when --template is used (default: governed_inject).",
    )
    parser.add_argument(
        "--fallback-a4",
        action="store_true",
        help="Use unbranded A4 default template fallback instead of a domain preset.",
    )
    parser.add_argument(
        "--healing",
        choices=("governed_placeholder", "schematic_svg", "generative_reconstruct"),
        default="governed_placeholder",
        help="Visual healing mode for broken media references (default: governed_placeholder).",
    )
    parser.add_argument(
        "--tags",
        help="Optional comma-separated Dublin Core metadata keywords written to docProps/core.xml.",
    )
    parser.add_argument(
        "--check-health",
        action="store_true",
        help="Probe GET /health on the compilation runtime and exit.",
    )
    return parser


def resolve_output_path(out_arg: str | None, server_filename: str) -> Path:
    safe_name = Path(server_filename).name or "compiled_document.docx"
    if not safe_name.lower().endswith(".docx"):
        safe_name = f"{safe_name}.docx"
    if not out_arg:
        return Path.cwd() / safe_name
    candidate = Path(out_arg)
    if candidate.exists() and candidate.is_dir():
        return candidate / safe_name
    if str(out_arg).endswith(("/", "\\")):
        candidate.mkdir(parents=True, exist_ok=True)
        return candidate / safe_name
    candidate.parent.mkdir(parents=True, exist_ok=True)
    return candidate


def main() -> int:
    args = build_parser().parse_args()
    base_url = os.environ.get("HFDCE_API_BASE_URL", DEFAULT_BASE_URL).rstrip("/")

    if args.check_health:
        return check_health(base_url)

    if not args.input:
        print(
            "Error: Provide an input Markdown file path (or '-' for stdin), or pass --check-health.",
            file=sys.stderr,
        )
        return 2

    api_key = os.environ.get("HFDCE_API_KEY", "").strip()
    if not api_key:
        print(
            "Error: HFDCE_API_KEY environment variable is not set.\n"
            f"Mint a free cardless Sandbox key (100 docs/mo) in 15 seconds at:\n  {SHOWCASE_URL}\n"
            "Then export HFDCE_API_KEY in your shell environment.",
            file=sys.stderr,
        )
        return 1

    if args.input == "-":
        markdown_payload = sys.stdin.buffer.read().decode("utf-8")
    else:
        input_path = Path(args.input)
        if not input_path.is_file():
            print(f"Error: Input file not found: {input_path}", file=sys.stderr)
            return 2
        markdown_payload = input_path.read_text(encoding="utf-8")

    if not markdown_payload.strip():
        print("Error: Input Markdown payload is empty.", file=sys.stderr)
        return 2

    payload: dict[str, object] = {
        "markdown_payload": markdown_payload,
        "delivery_mode": "auto",
        "visual_healing_mode": args.healing,
    }

    if args.template:
        tpl_path = Path(args.template)
        if not tpl_path.is_file():
            print(f"Error: Template .docx not found: {tpl_path}", file=sys.stderr)
            return 2
        payload["template_base64"] = base64.b64encode(tpl_path.read_bytes()).decode("ascii")
        payload["template_mode"] = args.template_mode
        payload["use_default_template_fallback"] = False
    elif args.fallback_a4:
        payload["template_base64"] = None
        payload["use_default_template_fallback"] = True
    else:
        payload["template_base64"] = None
        payload["template_preset"] = args.preset
        payload["use_default_template_fallback"] = False

    if args.tags:
        tags = [t.strip() for t in args.tags.split(",") if t.strip()]
        if tags:
            payload["metadata_tags"] = tags

    compile_url = _validate_url(f"{base_url}/v1/compile")
    ssl_ctx = ssl.create_default_context()
    body_bytes = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        compile_url,
        data=body_bytes,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json; charset=utf-8",
            "Accept": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=120, context=ssl_ctx) as resp:
            headers = resp.headers
            result = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        print(f"HTTP {exc.code} compilation error from {compile_url}:\n{err_body}", file=sys.stderr)
        if exc.code in (401, 403, 429):
            print(f"Manage or upgrade your API key quota at: {SHOWCASE_URL}", file=sys.stderr)
        return 1
    except urllib.error.URLError as exc:
        print(f"Network error contacting {base_url}: {exc.reason}", file=sys.stderr)
        return 1

    raw_filename = result.get("filename")
    server_filename = raw_filename if isinstance(raw_filename, str) and raw_filename else "compiled_document.docx"
    out_path = resolve_output_path(args.out, server_filename)

    raw_b64 = result.get("compiled_docx_base64")
    raw_url = result.get("presigned_url")

    if isinstance(raw_b64, str) and raw_b64:
        docx_bytes = base64.b64decode(raw_b64)
        delivery_used = "inline-base64"
    elif isinstance(raw_url, str) and raw_url:
        # Omit Authorization header on AWS S3 SigV4 pre-signed URLs
        s3_url = _validate_url(raw_url)
        s3_req = urllib.request.Request(s3_url, headers={"User-Agent": USER_AGENT}, method="GET")
        with urllib.request.urlopen(s3_req, timeout=120, context=ssl_ctx) as s3_resp:
            docx_bytes = s3_resp.read()
        delivery_used = "s3-presigned-5min"
    else:
        print("Error: Response contained neither compiled_docx_base64 nor presigned_url.", file=sys.stderr)
        return 1

    out_path.write_bytes(docx_bytes)

    compile_ms = headers.get("X-AST-Compile-Ms", "n/a")
    kernel = headers.get("X-AST-Kernel", "n/a")
    conservation = headers.get("X-AST-Conservation-Score", "n/a")
    tier = headers.get("X-API-Tier", "n/a")
    quota_rem = headers.get("X-Quota-Remaining", "n/a")
    preset_sel = headers.get("X-Template-Preset-Selected", args.preset)
    size_kb = round(len(docx_bytes) / 1024.0, 1)

    print(f"[OK] Wrote {out_path} ({size_kb} KB)")
    print(
        f"     Compile: {compile_ms} ms ({kernel}) | Preset: {preset_sel} | "
        f"Conservation: {conservation} | Delivery: {delivery_used} | Tier: {tier} | Quota Left: {quota_rem}"
    )

    raw_warnings = result.get("warnings")
    if isinstance(raw_warnings, list):
        for item in raw_warnings:
            if isinstance(item, str) and item:
                print(f"     Warning: {item}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())