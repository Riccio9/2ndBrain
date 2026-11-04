import { useEffect, useState } from "react";

import {
  createJournalEntry,
  updateJournalEntry,
} from "../../services/api";

function JournalEditor({
  entry,
  onSaved,
}) {
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");

  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    setError("");

    if (entry) {
      setTitle(entry.title ?? "");
      setContent(entry.content ?? "");
    } else {
      setTitle("");
      setContent("");
    }
  }, [entry]);

  async function handleSubmit(event) {
    event.preventDefault();

    const cleanTitle = title.trim();
    const cleanContent = content.trim();

    if (
      !cleanTitle ||
      !cleanContent ||
      saving
    ) {
      return;
    }

    try {
      setSaving(true);
      setError("");

      let savedEntry;

      if (entry) {
        savedEntry = await updateJournalEntry(
          entry.id,
          cleanTitle,
          cleanContent
        );
      } else {
        savedEntry = await createJournalEntry(
          cleanTitle,
          cleanContent
        );
      }

      if (!entry) {
        setTitle("");
        setContent("");
      }

      if (onSaved) {
        await onSaved(savedEntry);
      }
    } catch (error) {
      console.error(
        "Errore durante il salvataggio:",
        error
      );

      setError(
        "Non è stato possibile salvare la nota."
      );
    } finally {
      setSaving(false);
    }
  }

  const canSave =
    title.trim().length > 0 &&
    content.trim().length > 0 &&
    !saving;

  return (
    <form
      className="journal-editor"
      onSubmit={handleSubmit}
    >

      <input
        className="journal-title-input"
        type="text"
        placeholder="Titolo della nota"
        value={title}
        disabled={saving}
        onChange={(event) =>
          setTitle(event.target.value)
        }
      />

      <textarea
        className="journal-content-input"
        placeholder="Inizia a scrivere un pensiero..."
        value={content}
        disabled={saving}
        onChange={(event) =>
          setContent(event.target.value)
        }
      />

      {error && (
        <p className="journal-editor-error">
          {error}
        </p>
      )}

      <div className="journal-editor-footer">

        <span className="journal-character-count">
          {content.length > 0
            ? `${content.length} caratteri`
            : "Il tuo spazio per pensare"}
        </span>

        <button
          type="submit"
          disabled={!canSave}
        >

          {saving ? (
            <>
              <span className="save-spinner" />
              Salvataggio...
            </>
          ) : (
            <>
              <span>✓</span>

              {entry
                ? "Salva modifiche"
                : "Salva nota"}
            </>
          )}

        </button>

      </div>

    </form>
  );
}

export default JournalEditor;