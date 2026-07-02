# MediSuite AI Healthcare Platform

MediSuite 2.0 is an additive web platform. The original Tkinter application,
medical coding workflow, ICD-10/CPT-4 datasets, OCR flow, CLI, and claim PDF
generation remain available.

## Architecture

```text
medisuite/
  agents/       Independent healthcare agents and orchestration
  ai/           Provider-neutral LLM interface and provider adapters
  api/          FastAPI controllers
  services/     Clinical rules, OCR, and appointment services
  web/          Responsive dashboard
  config.py     Environment-based configuration
  database.py   SQLite schema and connection management
  repositories.py
  schemas.py
```

Supported providers are OpenAI, Gemini, Anthropic, Groq, DeepSeek,
Meta Llama through a configured compatible endpoint, and local Ollama.

## Security setup

Never commit API keys. Copy `.env.example` to `.env` and configure:

```env
LLM_PROVIDER=openai
LLM_MODEL=gpt-5.4
OPENAI_API_KEY=your_new_key
```

The application works in deterministic fallback mode without a key. Emergency
screening is always rule-first; model output cannot suppress an emergency alert.

## Run

```bash
python -m pip install -r requirements.txt
python web_main.py
```

Open `http://127.0.0.1:8000`. API documentation is available at
`http://127.0.0.1:8000/docs`.

The dashboard includes biomarker charts, insurance-risk indicators,
appointment rescheduling and cancellation, due-reminder banners, persistent
chat history, and a Comprehensive Care Plan that coordinates multiple agents.

Original entry points remain:

```bash
python app.py
python main.py --provider openai --model gpt-5.4
```

## Healthcare safety

Outputs are educational decision support, not diagnosis, prescribing, or a
coverage determination. Emergency warnings advise users to contact local
emergency services. Medicine doses and report reference ranges require
professional verification.

## Production deployment notes

- Place the application behind TLS and authenticated access.
- Replace local SQLite with managed PostgreSQL for multi-instance deployments.
- Encrypt protected health information at rest and in transit.
- Add organization-specific audit logging, retention, consent, and access rules.
- Complete HIPAA and local regulatory reviews before handling real patient data.
- Use a malware-scanning object store for uploads in production.
