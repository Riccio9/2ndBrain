# Second Brain — Backend

API REST di **Second Brain**, realizzata con **FastAPI**. Gestisce conversazioni, messaggi e note personali tramite **PostgreSQL** e comunica con un modello AI locale tramite **Ollama**.

**Stato:** 🚧 In sviluppo. Destinato attualmente all'esecuzione locale.

## Tecnologie

- Python 3.12 (ambiente di sviluppo incluso nello snapshot originale).
- FastAPI e Uvicorn.
- SQLAlchemy ORM e psycopg2.
- PostgreSQL.
- Pydantic / pydantic-settings.
- httpx per le richieste a Ollama.

## Requisiti

1. Python 3.12 e pip.
2. PostgreSQL in esecuzione su una porta raggiungibile (predefinita `5432`).
3. Database PostgreSQL chiamato `second_brain`, creato prima di avviare l'app.
4. Ollama attivo, con il modello `gemma3` disponibile (oppure un altro modello configurato).

## Installazione (Windows CMD)

Dalla cartella `second-brain-backend`:

```cmd
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Crea il database da pgAdmin oppure con PostgreSQL:

```sql
CREATE DATABASE second_brain;
```

Esegui `CREATE DATABASE` collegandoti inizialmente a un altro database, ad esempio `postgres`.

## Configurazione

Il backend usa queste variabili d'ambiente:

| Variabile | Scopo | Valore di esempio |
| --- | --- | --- |
| `DATABASE_URL` | Connessione SQLAlchemy a PostgreSQL | `postgresql+psycopg2://postgres:YOUR_PASSWORD@127.0.0.1:5432/second_brain` |
| `OLLAMA_BASE_URL` | Endpoint HTTP locale di Ollama | `http://localhost:11434` |
| `OLLAMA_MODEL` | Modello Ollama da usare | `gemma3` |

**Importante:** nella versione corrente `app/database.py` usa direttamente `os.getenv("DATABASE_URL", ...)`. Anche se `app/config.py` usa pydantic-settings e supporta un `.env`, `DATABASE_URL` non viene necessariamente caricata da quel file. Impostala nella shell prima di avviare Uvicorn, oppure aggiorna il codice per leggere un'unica configurazione centralizzata.

In CMD:

```cmd
set "DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@127.0.0.1:5432/second_brain"
set "OLLAMA_BASE_URL=http://localhost:11434"
set "OLLAMA_MODEL=gemma3"
```

Sostituisci `YOUR_PASSWORD` con la tua password locale. Se contiene caratteri riservati degli URL, codificali correttamente. **Non inserire mai password reali nel repository.**

## Avvio

Verifica di avere il database PostgreSQL avviato. Ollama deve essere raggiungibile e il modello scaricato:

```bash
ollama pull gemma3
ollama list
```

Quindi, nel terminale CMD configurato sopra:

```cmd
python -m uvicorn app.main:app --reload
```

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Health check: http://localhost:8000/health

All'avvio, `app/main.py` esegue `Base.metadata.create_all(bind=engine)`, creando le tabelle mancanti. **Non sostituisce le migrazioni dello schema**: le modifiche strutturali successive richiedono uno strumento come Alembic.

## Endpoint principali

| Metodo | Endpoint | Descrizione |
| --- | --- | --- |
| GET | `/health` | Controllo del servizio |
| POST | `/chat` | Invia un messaggio all'assistente AI |
| GET | `/conversations` | Elenca le conversazioni |
| POST | `/conversations` | Crea una conversazione |
| GET | `/conversations/{id}` | Legge una conversazione |
| GET | `/conversations/{id}/messages` | Elenca i messaggi |
| PATCH | `/conversations/{id}` | Aggiorna il titolo |
| DELETE | `/conversations/{id}` | Elimina una conversazione |
| GET | `/journal` | Elenca le note |
| POST | `/journal` | Crea una nota |
| GET | `/journal/{id}` | Legge una nota |
| PUT | `/journal/{id}` | Aggiorna una nota |
| DELETE | `/journal/{id}` | Elimina una nota |

Gli schemi precisi dei payload sono consultabili in `/docs`.

## Modello dati

```text
Conversation (conversations)
  id (PK)
  title
  created_at
     |
     | 1:N
     v
Message (messages)
  id (PK)
  conversation_id (FK -> conversations.id, ON DELETE CASCADE)
  role
  content
  created_at

JournalEntry (journal_entries)
  id (PK)
  title
  content
  mood
  energy
  stress
  created_at
```

Le note del journal non hanno attualmente una chiave esterna verso le conversazioni.

## Struttura del codice

```text
app/
├── api/         # rotte chat, conversations, journal
├── llm/         # client HTTP Ollama
├── models/      # modelli SQLAlchemy
├── schemas/     # modelli Pydantic
├── services/    # logica del journal
├── config.py    # configurazione AI
├── database.py  # engine e sessioni PostgreSQL
└── main.py      # app FastAPI, CORS e router
```

## Qualità e sicurezza

```cmd
python -m pytest
python -m ruff check .
```

Questi sono comandi utili per eseguire i controlli; la presenza di una suite di test completa **non è garantita** dallo stato attuale del progetto.

Attualmente non è prevista autenticazione applicativa: evita di esporre il servizio su Internet e non usare dati personali reali in una demo pubblica. Tieni fuori da Git `.env`, `.venv`, credenziali, dump del database e file generati.

## Prossimi passi

- [ ] Centralizzare e validare la configurazione.
- [ ] Introdurre migrazioni Alembic effettive e versionate.
- [ ] Aumentare la copertura dei test.
- [ ] Gestire autenticazione/autorizzazione prima di un deployment pubblico.
- [ ] Aggiungere logging e gestione errori strutturati.

Consulta il [README principale](../README.md) e quello del [frontend](../second-brain-frontend/README.md).
