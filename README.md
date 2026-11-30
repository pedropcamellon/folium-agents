# Folium Agents

Folium Agents connects conversational chat to EHR evidence through vendor-specific connectors. Launch from Epic into a read-only chat for one authorized patient, then inspect the answer's citations and any warnings about missing or incomplete records.

This is a synthetic-data training app, not a production deployment guide. It does not authenticate clinicians, diagnose, recommend treatment, or change the medical record. See [Epic chat](docs/epic-chat.md) for supported features and limitations.

## Run the Epic sandbox

You need Docker Desktop, access to a non-production Epic sandbox/LaunchPad registration, and a configured model endpoint for chat. Use synthetic sandbox records only.

Create a repository-root `.env` file with local values. Keep it private and do not paste credentials, authorization URLs, or patient data into source control, chat logs, or issue files:

```dotenv
EPIC_CLIENT_ID=your-sandbox-client-id
EPIC_REDIRECT_URI=http://localhost:8000/api/epic/callback
EPIC_TOKEN_AUTH_METHOD=none
FOLIUM_AGENTS_FRONTEND_ORIGIN=http://localhost:3000
FOLIUM_AGENTS_MODEL_BASE_URL=https://your-model-resource.example/openai/v1
FOLIUM_AGENTS_MODEL_NAME=your-model-deployment
FOLIUM_AGENTS_MODEL_API_KEY=your-local-model-key
FOLIUM_AGENTS_MODEL_API_KEY_HEADER=api-key
```

The code defaults `EPIC_ISSUER` to `https://fhir.epic.com/interconnect-fhir-oauth/api/FHIR/R4`; set it only when the launch issuer must differ. The launch `iss` must exactly match this setting, and the app-registration callback must exactly match `EPIC_REDIRECT_URI`. The model URL, deployment name, and key are required for chat responses. For Epic registration, launch instructions, and known issues, follow the [Epic guide](docs/epic-sandbox.md).

Start the services from the repository root:

```bash
docker compose up --build
```

Check `http://localhost:8000/healthz` returns `{"status":"ok"}`, then open **http://localhost:3000**. Use `localhost` consistently for the browser, registered callback, and Epic launch URL; mixing it with `127.0.0.1` changes the browser origin and cookie context. Continue with [Launch from Epic](docs/epic-sandbox.md#launch-from-epic).

After changing Compose-provided environment values, recreate the API:

```bash
docker compose up -d --no-deps --force-recreate api
```

Wait for `/healthz` to respond before launching again. API recreation clears pending authorization; start a fresh Epic launch rather than refreshing an old callback.

Compose binds both web services to loopback, and its model-response logging is enabled for synthetic-data debugging. Do not use this setup with real patient data or production log sinks. Stop with `Ctrl+C`, then run `docker compose down`; do not add `-v` unless you intend to delete saved connections and keys.

### Secondary path: standalone patient search

The app's `/patients` page remains available for a non-launch sandbox workflow: search by demographics, select a candidate explicitly, then authorize that patient's chat separately. Search results are candidates, not a patient roster. This is separate from the primary Epic-launched workflow.

## Architecture

Connectors are developed and validated independently against authorized sandbox or synthetic data. They should use supported APIs, least-privilege access, preserve source provenance, and avoid writes unless a separately reviewed workflow explicitly requires them.

The harness core provides vendor-neutral agent capabilities and discovers optional modules through package entry points. Modules own their domain APIs, authentication, data mapping, and module-specific commands; the core does not import concrete EHR implementations.

## Project layout

- `src/folium_agents/cli.py` — shared command-line routing
- `src/folium_agents/core/` — module contract and vendor-neutral runtime
- `src/folium_agents/core/ehr.py` — provider-neutral EHR chat contract
- `src/folium_agents/epic/` — Epic SMART/FHIR connector and CLI
- `src/folium_agents/api/` — FastAPI chat API and provider registry
- `frontend/` — Next.js clinician chat
- `terraform/` — Azure OpenAI account and model deployment
- `docker-compose.yml` — local web app services
- `src/folium_agents/openemr.py` — read-only OpenEMR FHIR client
- `docs/epic-sandbox.md` — Epic sandbox setup and launch instructions
- `docs/epic-chat.md` — Epic chat feature overview, implemented behavior, and boundaries
- `docs/openemr-demo.md` — OpenEMR demo setup and current proof

## Development

Local Compose currently enables `FOLIUM_AGENTS_LOG_MODEL_RESPONSES=true` and disables required citations with `FOLIUM_AGENTS_REQUIRE_MODEL_CITATIONS=false` for synthetic-data debugging. Model answer text appears in API container logs. Never enable response logging with real patient data or production log sinks. Outside Compose, response logging defaults off and citations remain required.

Requires Python 3.11 or later and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run pytest
uv run ruff check .
```

For connector discovery without web chat:

```bash
uv run folium-agents epic discover
```

The CLI is optional and is not started by Compose.

Folium Agents lets a user talk to their EHR through a local FastAPI + Next.js app. The API discovers EHR connectors through entry points; Epic is one connector and does not define the product or chat workflow. See [docs/epic-chat.md](docs/epic-chat.md) for the Epic feature overview and current implementation boundaries.

Compose retains separately authorized patient connections across API reloads using encrypted storage and a separate key volume; chart/chat contents are not persisted. See the chat guide for expiry, local revocation, safe correlation-ID diagnostics and the remaining clinician-identity/Epic-approval limitations.

For local Luna chat, create the ignored `.env.azure-local` file and keep its Azure key there, not in Compose or source control. The API service loads this file on every container creation. Set `FOLIUM_AGENTS_MODEL_BASE_URL` to `https://folium-agents-dev-luna.openai.azure.com/openai/v1`, `FOLIUM_AGENTS_MODEL_NAME=gpt-6-luna`, `FOLIUM_AGENTS_MODEL_API_KEY` to the key from the Azure account's Keys and Endpoint page, and `FOLIUM_AGENTS_MODEL_REASONING_EFFORT=low`. The API uses the OpenAI SDK Responses API so Luna can use function tools with low reasoning effort.

The `terraform/dev.backend.hcl` file holds the Azure Blob backend settings. Initialize with `terraform -chdir=terraform init -backend-config=dev.backend.hcl`, then run `terraform -chdir=terraform plan` or `apply`. Azure CLI authentication is used for remote state; no storage key is required. Supply resource variables through Terraform's standard variable mechanisms.

### Frontend API URL

Compose defaults `NEXT_PUBLIC_FOLIUM_AGENTS_API_URL` to `http://localhost:8000` and passes overrides to the frontend build and development server. If running the frontend outside Compose, set a URL the browser can reach; when unset, the frontend logs an error and falls back to the page hostname on port 8000. Do not use the Compose-only hostname `api`.

The local API accepts frontend origins on port 3000 for `localhost`, `127.0.0.1`, and `0.0.0.0`. Prefer opening `http://localhost:3000`; `0.0.0.0` is normally a server bind address, but opening it in a browser produces a distinct origin that must also pass the API's CORS preflight.
