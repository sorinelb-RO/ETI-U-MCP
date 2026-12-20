# ETI U IN A BOX — MCP Server

A small, read-only MCP service that exposes selected ETI U IN A BOX learning functions over **MCP Streamable HTTP**.

## Included tools

1. `eti_search_knowledge` — lexical search over the project's bundled reference library. Results include source filenames and excerpts.
2. `eti_validate_epistemic_claim` — preliminary E1–E4 classification aid. It is not a fact-checker and does not independently verify claims.
3. `eti_build_communication_protocol` — creates a hypothetical message-protocol draft. It does not transmit or broadcast messages.

The service does not call the OpenAI API and contains no API keys.

## Repository layout

```text
ETI-U-MCP/
├── server.py
├── requirements.txt
├── render.yaml
├── README.md
├── .gitignore
├── knowledge/
│   ├── ETI-*.md
│   ├── ETIU-*.md
│   └── ...
└── tests/
    └── test_server_smoke.py
```

## Deploy on Render

Create a **Web Service** from this GitHub repository.

- Runtime: Python
- Build command: `pip install -r requirements.txt`
- Start command: `python server.py`
- Health check path: `/health`
- Plan: Free for initial testing

Render supplies `PORT`; the server binds to `0.0.0.0:$PORT`. The MCP endpoint is `/mcp`.

After deployment:
- Health: `https://YOUR-SERVICE.onrender.com/health`
- MCP: `https://YOUR-SERVICE.onrender.com/mcp`

The free service may spin down after inactivity and can take time to wake up. It is suitable for a prototype, not a production availability commitment.

## Local development

Python 3.11+ is recommended.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python server.py
```

The service listens on `http://localhost:10000` by default.

## Important epistemic and safety boundaries

- This project explores hypothetical communication with extraterrestrial intelligence.
- It does not claim that extraterrestrial contact has occurred.
- It does not transmit, broadcast, or receive messages from extraterrestrial entities.
- E1–E4 classification is a preliminary reasoning aid, not scientific verification.
- Search results are excerpts from bundled project documents, not independent validation.

## Security notes

The initial prototype exposes read-only/search and text-generation tools without user authentication. Do not add private data, secrets, API keys, or personal information to this repository. Before public production use, add authentication, request limits, monitoring, and a review of the OpenAI directory's current security requirements.

## Source and project

- Main project: https://github.com/sorinelb-RO/AGENTS
- ETI U IN A BOX website: https://love.stepinside.ro/eti-u.html
