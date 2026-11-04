# Second Brain 🧠

> Applicazione web personale per raccogliere note, gestire un diario e interagire con i propri contenuti tramite un assistente AI locale.

**Stato:** 🚧 In sviluppo (work in progress). Il progetto non è attualmente pensato per un deployment pubblico o multiutente.

## Panoramica

Second Brain nasce per riunire in un unico spazio conversazioni, idee e appunti. Include una chat con un modello linguistico eseguito localmente tramite **Ollama**, un **journal** per organizzare note personali e la persistenza dei dati in **PostgreSQL**.

L'assistente è progettato per consultare il journal quando pertinente e gestire alcune operazioni sulle note attraverso il backend. Il comportamento effettivo dell'AI dipende dal modello locale e va verificato durante l'utilizzo.

## Funzionalità presenti nel codice

- Interfaccia di chat con risposte generate da Ollama.
- Conversazioni e messaggi persistenti nel database, con endpoint per consultarli e gestirli.
- Journal: creazione, elenco, modifica ed eliminazione delle note.
- Integrazione tra assistente e journal per consultazione e operazioni sulle note.
- Documentazione interattiva delle API FastAPI (`/docs`).

## Stack tecnologico

| Livello | Tecnologie |
| --- | --- |
| Frontend | React 19, Vite 8, JavaScript, CSS |
| Backend | Python 3.12 (ambiente di sviluppo), FastAPI, SQLAlchemy, Pydantic |
| Database | PostgreSQL, driver psycopg2 |
| AI locale | Ollama (modello predefinito `gemma3`) |
| Tooling | ESLint, pytest, Ruff, Dockerfile separati |

## Architettura

```text
Browser (React/Vite :5173)
          |
          | HTTP / JSON
          v
FastAPI (:8000) --------> PostgreSQL (:5432)
          |
          +--------------> Ollama (:11434)
```

> I servizi sono pensati per lo sviluppo locale. I Dockerfile sono presenti, ma non è incluso un ambiente Docker Compose completo.

## Struttura del repository

```text
second-brain/
├── README.md
├── .gitignore
├── second-brain-frontend/
│   ├── README.md
│   ├── src/
│   ├── public/
│   └── package.json
└── second-brain-backend/
    ├── README.md
    ├── app/
    │   ├── api/
    │   ├── llm/
    │   ├── models/
    │   ├── schemas/
    │   └── services/
    └── requirements.txt
```

## Avvio rapido in locale

### Prerequisiti

- Node.js compatibile con Vite 8 (Node.js 22.12+ o 20.19+; raccomandata una versione LTS recente).
- Python 3.12 e `pip`.
- PostgreSQL avviato, con database `second_brain` creato.
- Ollama installato e in esecuzione, con il modello `gemma3` scaricato.

### 1. Clona il progetto

```bash
git clone https://github.com/TUO-USERNAME/second-brain.git
cd second-brain
```

Sostituisci `TUO-USERNAME` con il tuo nome utente GitHub dopo aver creato il repository.

### 2. Configura e avvia il backend

Su Windows CMD:

```cmd
cd second-brain-backend
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
set "DATABASE_URL=postgresql+psycopg2://postgres:LA_TUA_PASSWORD@127.0.0.1:5432/second_brain"
set "OLLAMA_BASE_URL=http://localhost:11434"
set "OLLAMA_MODEL=gemma3"
python -m uvicorn app.main:app --reload
```

**Nota:** la versione attuale di `app/database.py` legge `DATABASE_URL` dalle variabili d'ambiente del processo. Scriverla soltanto in un file `.env` non garantisce che venga caricata dal database engine: in CMD usa `set`, oppure modifica la configurazione per caricare esplicitamente il file.

FastAPI: http://localhost:8000/docs

### 3. Prepara Ollama

In un altro terminale:

```bash
ollama pull gemma3
ollama list
```

Verifica che il servizio Ollama sia avviato. Il backend usa per impostazione predefinita `http://localhost:11434`.

### 4. Avvia il frontend

In un nuovo terminale, dalla radice del repository:

```bash
cd second-brain-frontend
npm ci
npm run dev
```

Interfaccia: http://localhost:5173

Per istruzioni dettagliate consulta i README dedicati: [Frontend](second-brain-frontend/README.md) · [Backend](second-brain-backend/README.md).

## Stato e prossimi passi

- [x] Struttura frontend/backend separata.
- [x] Chat con modello AI locale.
- [x] API per conversazioni, messaggi e journal.
- [x] Persistenza con PostgreSQL.
- [ ] Migrazioni del database versionate con Alembic.
- [ ] Test automatici più estesi e CI.
- [ ] Configurazione completa tramite variabili d'ambiente ed esempi di deployment.
- [ ] Gestione degli errori e rifinitura UX.
- [ ] Sicurezza e autenticazione prima di un eventuale accesso multiutente/pubblico.

Questa checklist indica priorità di sviluppo, non una roadmap con scadenze definite.

## Sicurezza e privacy

Il codice contiene funzionalità legate a note e conversazioni personali. **Non pubblicare** file `.env`, credenziali PostgreSQL, database, backup o dati reali. Il fatto che il modello AI sia locale non rende automaticamente sicura l'esposizione del backend su Internet. Prima di un deployment pubblico sono necessarie ulteriori misure di sicurezza.

## Contributi e licenza

MIT License
