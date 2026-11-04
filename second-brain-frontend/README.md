# Second Brain — Frontend

Interfaccia web di **Second Brain**, sviluppata con **React 19**, **Vite 8**, JavaScript e CSS. Questa cartella contiene la chat, la navigazione tra conversazioni e il journal.

**Stato:** 🚧 In sviluppo.

## Funzionalità implementate

- Chat con visualizzazione dei messaggi e indicatore di risposta in corso.
- Sidebar per navigare tra conversazioni e aprirne una nuova.
- Journal con elenco, editor e cancellazione delle note.
- Chiamate HTTP al backend FastAPI tramite `src/services/api.js`.

## Requisiti

- Node.js compatibile con Vite 8 (almeno 20.19+ o 22.12+).
- npm.
- Backend Second Brain avviato su `http://localhost:8000`.

## Avvio in sviluppo

Apri un terminale nella cartella `second-brain-frontend`:

```bash
npm ci
npm run dev
```

Apri http://localhost:5173 (indirizzo predefinito di Vite, se la porta è libera).

## Script disponibili

```bash
npm run dev      # server di sviluppo
npm run build    # build di produzione (solo frontend)
npm run preview  # anteprima della build
npm run lint     # controlli ESLint
```

## Struttura principale

```text
src/
├── App.jsx
├── components/
│   ├── chat/
│   ├── journal/
│   └── layout/
├── pages/
│   ├── ChatPage.jsx
│   └── JournalPage.jsx
├── services/
│   └── api.js
└── index.css
```

## Collegamento al backend

In `src/services/api.js` l'URL dell'API è attualmente **hardcoded**:

```js
const API_URL = "http://localhost:8000";
```

Per cambiare host/porta è necessario modificare questo valore. Come miglioramento futuro si prevede l'utilizzo di `import.meta.env.VITE_API_URL` con una variabile d'ambiente Vite.

Le richieste includono `/chat`, `/conversations` e `/journal`. Le regole CORS attuali del backend consentono gli origin locali `localhost:5173` e `127.0.0.1:5173`.

## Note sullo sviluppo

Questo progetto utilizza componenti React e CSS personalizzato. Alcuni file di componenti sono attualmente vuoti o segnaposto: non tutte le parti della struttura rappresentano funzionalità complete.

L'app richiede il backend per gestire chat e note: avviare solo il frontend non basta a utilizzare tutte le funzionalità.

## Prossimi miglioramenti

- [ ] Gestire l'URL API tramite variabili d'ambiente.
- [ ] Migliorare stati di errore e feedback utente.
- [ ] Aggiungere test dell'interfaccia.
- [ ] Rifinire accessibilità e responsive design.

Consulta anche il [README principale](../README.md) e quello del [backend](../second-brain-backend/README.md).
