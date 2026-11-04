import { useState } from "react";

function ChatInput({ onSend }) {
  const [text, setText] = useState("");

  function handleSubmit(event) {
    event.preventDefault();

    if (!text.trim()) {
      return;
    }

    onSend(text);

    setText("");
  }

  return (
    <form onSubmit={handleSubmit}>
      <input
        type="text"
        value={text}
        onChange={(event) => setText(event.target.value)}
        placeholder="Scrivi un messaggio..."
      />

      <button type="submit">
        ➤
      </button>
    </form>
  );
}

export default ChatInput;