from __future__ import annotations

import os
import re
import json
from pathlib import Path
from typing import Optional

from fastmcp import FastMCP
from starlette.applications import Starlette
from starlette.requests import Request
from starlette.responses import JSONResponse, PlainTextResponse
from mcp.types import ToolAnnotations
from starlette.routing import Mount, Route
import uvicorn

BASE_DIR = Path(__file__).resolve().parent
KNOWLEDGE_DIR = BASE_DIR / "knowledge"

mcp = FastMCP(
    name="ETI U IN A BOX MCP",
    instructions=(
        "Educational and research tools for exploring hypothetical communication "
        "with extraterrestrial intelligence. Distinguish evidence from theory, "
        "speculation, and imaginative exploration. Never imply actual contact "
        "with extraterrestrial intelligence."
    ),
)

def load_documents():
    docs = []
    for path in sorted(KNOWLEDGE_DIR.rglob("*")):
        if not path.is_file():
            continue
        suffix = path.suffix.lower()
        try:
            if suffix in {".md", ".txt"}:
                text = path.read_text(encoding="utf-8", errors="replace")
            elif suffix == ".docx":
                try:
                    from docx import Document
                    doc = Document(path)
                    text = "\n".join(p.text for p in doc.paragraphs if p.text.strip())
                    for table in doc.tables:
                        for row in table.rows:
                            text += "\n" + " | ".join(cell.text for cell in row.cells)
                except Exception:
                    continue
            else:
                continue
            if text.strip():
                docs.append({"name": path.name, "path": str(path.relative_to(KNOWLEDGE_DIR)), "text": text})
        except OSError:
            continue
    return docs

DOCUMENTS = load_documents()

def tokenize(value: str) -> set[str]:
    return {t.lower() for t in re.findall(r"[A-Za-z0-9À-ž_'-]{2,}", value)}

@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        openWorldHint=False
    )
)
def eti_search_knowledge(query: str, module: Optional[str] = None, max_results: int = 5) -> dict:
    """Search the ETI U IN A BOX reference library and return relevant excerpts with source names.

    Args:
        query: A question or keywords to search for.
        module: Optional filename or topic filter, e.g. Astrolinguistics, Heptapoda, Epistemic.
        max_results: Maximum number of excerpts, from 1 to 10.
    """
    if not query or not query.strip():
        return {"error": "Please provide a non-empty query.", "results": []}
    max_results = max(1, min(int(max_results), 10))
    q_terms = tokenize(query)
    if not q_terms:
        return {"query": query, "results": [], "message": "No searchable terms found."}

    ranked = []
    for doc in DOCUMENTS:
        if module and module.lower() not in (doc["name"] + " " + doc["path"]).lower():
            continue
        text = doc["text"]
        chunks = re.split(r"\n(?=#{1,6}\s)|\n{2,}", text)
        for i, chunk in enumerate(chunks):
            chunk = chunk.strip()
            if len(chunk) < 40:
                continue
            terms = tokenize(chunk)
            overlap = len(q_terms & terms)
            if overlap:
                score = overlap / max(1, len(q_terms)) + min(overlap / max(1, len(terms)), 0.15)
                ranked.append((score, doc["path"], chunk[:1800]))
    ranked.sort(key=lambda x: x[0], reverse=True)
    results, seen = [], set()
    for score, source, excerpt in ranked:
        key = (source, excerpt[:120])
        if key in seen:
            continue
        seen.add(key)
        results.append({
            "source": source,
            "relevance_score": round(score, 3),
            "excerpt": excerpt,
            "epistemic_note": "A retrieved passage is a source excerpt, not independent verification of its claims."
        })
        if len(results) >= max_results:
            break
    return {
        "query": query,
        "module_filter": module,
        "documents_indexed": len(DOCUMENTS),
        "results": results,
        "message": "No matching excerpts found." if not results else "Results are excerpts from the local ETI reference library."
    }

@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        openWorldHint=False
    )
)
def eti_classify_epistemic_claim(claim: str) -> dict:
    """Provide a preliminary E1-E4 epistemic classification checklist for a claim.

    This is a reasoning aid, not an automated scientific fact-check or verification.
    E1 = empirical evidence; E2 = scientific theories/methods; E3 = speculative
    hypothesis; E4 = fiction, metaphor, or imaginative experiment.
    """
    if not claim or not claim.strip():
        return {"error": "Please provide a claim to examine."}
    text = claim.strip()
    low = text.lower()
    cues = {
        "E1": ["measured", "observed", "dataset", "experiment", "replicated", "peer-reviewed", "measurement", "observa", "măsurat", "experiment"],
        "E2": ["model", "theory", "framework", "method", "theoretical", "modelul", "teorie", "metodă"],
        "E3": ["might", "could", "possibly", "hypothesis", "speculative", "may be", "ar putea", "posibil", "ipotez", "specul"],
        "E4": ["fiction", "fictional", "metaphor", "imaginary", "science-fiction", "arrival", "ficți", "metafor", "imaginar"]
    }
    counts = {level: sum(1 for cue in terms if cue in low) for level, terms in cues.items()}
    suggested = max(counts, key=counts.get) if max(counts.values()) else "Undetermined"
    flags = []
    if re.search(r"\b(proves?|proven|demonstrates?|confirms?)\b", low) or any(x in low for x in ["dovedește", "demonstrează", "confirmă"]):
        flags.append("Strong certainty wording: identify the underlying evidence and whether it supports this exact conclusion.")
    if any(x in low for x in ["extraterrestrial", "alien", "eti", "extraterestr"]):
        flags.append("Do not infer extraterrestrial origin from an unexplained signal or anomaly alone.")
    if not any(x in low for x in ["source", "study", "paper", "dataset", "experiment", "surs", "studi", "date", "experiment"]):
        flags.append("No source or evidence reference is apparent in the supplied wording.")
    return {
        "claim": text,
        "preliminary_classification": suggested,
        "cue_counts": counts,
        "limitations": [
            "Classification is provisional and based only on wording, not external fact-checking.",
            "E1 requires traceable empirical evidence and appropriate reproducibility.",
            "E2 describes established theories or methods, not proof of a particular claim.",
            "E3 is a hypothesis requiring testing; E4 is imaginative, fictional, or metaphorical.",
            "A claim may contain components at more than one epistemic level."
        ],
        "review_flags": flags,
        "recommended_next_step": "Request the original source, method, data, and independent replication before treating the claim as established."
    }

@mcp.tool(
    annotations=ToolAnnotations(
        readOnlyHint=True,
        destructiveHint=False,
        openWorldHint=False
    )
)
def eti_build_communication_protocol(
    objective: str,
    message_content: str,
    assumed_recipient: str = "Unknown non-human recipient",
    encoding: str = "mathematical and symbolic",
) -> dict:
    """Draft a clearly hypothetical, reviewable structure for a message intended for an unknown recipient.

    Does not transmit, broadcast, or contact any entity.
    """
    if not objective.strip() or not message_content.strip():
        return {"error": "Both objective and message_content are required."}
    return {
        "status": "draft_only",
        "notice": "This is a conceptual exercise. The tool does not transmit or broadcast messages and does not establish contact.",
        "protocol": {
            "objective": objective.strip(),
            "assumed_recipient": assumed_recipient.strip(),
            "encoding_approach": encoding.strip(),
            "stages": [
                {"stage": 1, "name": "Mathematical primitives", "purpose": "Introduce countable patterns or simple relations with minimal cultural assumptions."},
                {"stage": 2, "name": "Reference frame", "purpose": "Define units, repetition, sequence, and any assumed physical constants explicitly."},
                {"stage": 3, "name": "Message payload", "purpose": "Present the supplied content in small, testable semantic units."},
                {"stage": 4, "name": "Redundancy and error detection", "purpose": "Repeat key structures and specify checks where possible."},
                {"stage": 5, "name": "Interpretation limits", "purpose": "List assumptions, ambiguities, and alternative interpretations."}
            ],
            "message_content": message_content.strip(),
            "review_checklist": [
                "Are symbols and units defined without relying on human cultural conventions?",
                "Can the sequence and boundaries be detected?",
                "Are multiple interpretations documented?",
                "Is the message distinguishable from natural patterns and noise?",
                "Has no claim of actual transmission or contact been made?"
            ]
        }
    }

async def health(request: Request):
    return JSONResponse({
        "status": "ok",
        "service": "ETI U IN A BOX MCP",
        "version": "0.1.0",
        "knowledge_documents": len(DOCUMENTS),
        "mcp_endpoint": "/mcp"
    })

async def openai_domain_challenge(request: Request):
    return PlainTextResponse(
        "hx16wqXeCKsoLRl_IviOgkHiPlS3XFqWsHNjcrd7lDo"
    )

mcp_app = mcp.http_app(path="/mcp")
app = Starlette(
    routes=[
        Route("/health", health, methods=["GET"]),
        Route(
            "/.well-known/openai-apps-challenge",
            openai_domain_challenge,
            methods=["GET"],
        ),
        Mount("/", app=mcp_app),
    ],
    lifespan=mcp_app.lifespan,
)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
