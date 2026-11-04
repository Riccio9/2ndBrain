function JournalList({
  entries,
  selectedEntry,
  onSelect,
}) {
  if (!entries || entries.length === 0) {
    return null;
  }

  return (
    <div className="journal-list">

      {entries.map((entry) => {
        const isSelected =
          selectedEntry?.id === entry.id;

        return (
          <button
            key={entry.id}
            type="button"
            className={`journal-item ${
              isSelected ? "active" : ""
            }`}
            onClick={() => onSelect(entry)}
          >

            <div className="journal-item-content">

              <h4>
                {entry.title || "Senza titolo"}
              </h4>

              <p>
                {entry.content ||
                  "Nessun contenuto"}
              </p>

            </div>

            <span className="journal-item-arrow">
              ›
            </span>

          </button>
        );
      })}

    </div>
  );
}

export default JournalList;