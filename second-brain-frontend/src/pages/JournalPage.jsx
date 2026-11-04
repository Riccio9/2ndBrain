import { useCallback, useEffect, useState } from "react";
import JournalList from "../components/journal/JournalList";
import JournalEditor from "../components/journal/JournalEditor";

import {
  getJournalEntries,
  deleteJournalEntry,
} from "../services/api";

function JournalPage() {
  const [entries, setEntries] = useState([]);
  const [selectedEntry, setSelectedEntry] = useState(null);

  const [loading, setLoading] = useState(true);
  const [deleting, setDeleting] = useState(false);

  const [error, setError] = useState("");

  // =========================
  // LOAD
  // =========================

  const loadEntries = useCallback(async () => {
    try {
      setLoading(true);
      setError("");

      const data = await getJournalEntries();

      setEntries(
        Array.isArray(data) ? data : []
      );
    } catch (error) {
      console.error(
        "Errore nel caricamento del journal:",
        error
      );

      setError(
        "Non è stato possibile caricare le note."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadEntries();
  }, [loadEntries]);

  // =========================
  // SELECT
  // =========================

  function handleSelectEntry(entry) {
    setSelectedEntry(entry);
  }

  // =========================
  // NEW
  // =========================

  function handleNewEntry() {
    setSelectedEntry(null);
    setError("");
  }

  // =========================
  // SAVED
  // =========================

  async function handleSaved(savedEntry) {
    await loadEntries();

    if (savedEntry) {
      setSelectedEntry(savedEntry);
    }
  }

  // =========================
  // DELETE
  // =========================

  async function handleDeleteEntry() {
    if (!selectedEntry || deleting) {
      return;
    }

    const title =
      selectedEntry.title?.trim() ||
      "questa nota";

    const confirmed = window.confirm(
      `Vuoi davvero eliminare "${title}"?\n\nQuesta operazione non può essere annullata.`
    );

    if (!confirmed) {
      return;
    }

    try {
      setDeleting(true);
      setError("");

      await deleteJournalEntry(
        selectedEntry.id
      );

      setSelectedEntry(null);

      await loadEntries();
    } catch (error) {
      console.error(
        "Errore durante l'eliminazione:",
        error
      );

      setError(
        "Non è stato possibile eliminare la nota."
      );
    } finally {
      setDeleting(false);
    }
  }

  return (
    <div className="journal-page">

      {/* HEADER */}

      <header className="journal-header">
        <div className="journal-header-copy">
          <h2>Journal</h2>

          <p>
            Raccogli pensieri, idee e appunti nel tuo
            Second Brain.
          </p>
        </div>

        <div className="journal-header-actions">

          {!loading && (
            <div className="journal-count">
              <strong>
                {entries.length}
              </strong>

              <span>
                {entries.length === 1
                  ? "nota"
                  : "note"}
              </span>
            </div>
          )}

          <button
            type="button"
            className="journal-new-button"
            onClick={handleNewEntry}
          >
            <span className="journal-new-button-icon">
              +
            </span>

            <span>Nuova nota</span>
          </button>

        </div>
      </header>


      {/* WORKSPACE */}

      <section className="journal-workspace">

        {/* SIDEBAR */}

        <aside className="journal-sidebar">

          <div className="journal-sidebar-header">

            <div>
              <span className="journal-eyebrow">
                LIBRERIA
              </span>

              <h3>
                Le tue note
              </h3>
            </div>

            {!loading && (
              <span className="journal-total">
                {entries.length}
              </span>
            )}

          </div>


          {/* LIST */}

          <div className="journal-list-container">

            {loading ? (

              <div className="journal-loading">
                <div className="journal-loading-spinner" />

                <span>
                  Caricamento note...
                </span>
              </div>

            ) : error ? (

              <div className="journal-empty">

                <div className="journal-empty-icon">
                  !
                </div>

                <strong>
                  Si è verificato un errore
                </strong>

                <p>
                  {error}
                </p>

                <button
                  type="button"
                  className="journal-retry-button"
                  onClick={loadEntries}
                >
                  Riprova
                </button>

              </div>

            ) : entries.length === 0 ? (

              <div className="journal-empty">

                <div className="journal-empty-icon">
                  ✎
                </div>

                <strong>
                  Nessuna nota
                </strong>

                <p>
                  Inizia scrivendo il tuo primo pensiero.
                </p>

              </div>

            ) : (

              <JournalList
                entries={entries}
                selectedEntry={selectedEntry}
                onSelect={handleSelectEntry}
              />

            )}

          </div>

        </aside>


        {/* EDITOR */}

        <main className="journal-editor-area">

          {/* TOPBAR */}

          <div className="journal-editor-topbar">

            <div className="journal-editor-status">
              <span className="status-dot" />

              <span>
                {selectedEntry
                  ? "Modifica nota  "
                  : "Nuova nota  "}
              </span>
            </div>


            {selectedEntry && (

              <div className="journal-editor-actions">

                {/* DELETE */}

                <button
                  style={{ marginLeft: '20px' }}
                  type="button"
                  className="journal-delete-button"
                  onClick={handleDeleteEntry}
                  disabled={deleting}
                >

                  {deleting ? (

                    <>
                      <span className="delete-spinner" />

                      <span>
                        Eliminazione...
                      </span>
                    </>

                  ) : (

                    <>
                      <svg
                        width="15"
                        height="15"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="2"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        aria-hidden="true"
                      >
                        <path d="M3 6h18" />
                        <path d="M8 6V4h8v2" />
                        <path d="M19 6l-1 14H6L5 6" />
                        <path d="M10 11v5" />
                        <path d="M14 11v5" />
                      </svg>

                      <span>
                        Elimina
                      </span>
                    </>

                  )}

                </button>


                {/* CLOSE */}

                <button
                  type="button"
                  className="journal-close-entry"
                  onClick={handleNewEntry}
                  disabled={deleting}
                  aria-label="Chiudi nota"
                  title="Chiudi nota"
                >
                  ×
                </button>

              </div>

            )}

          </div>


          {/* EDITOR */}

          <JournalEditor
            entry={selectedEntry}
            onSaved={handleSaved}
          />

        </main>

      </section>

    </div>
  );
}

export default JournalPage;