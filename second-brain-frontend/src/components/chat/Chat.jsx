
import { useState } from "react";
import MessageList from "./MessageList";
import ChatInput from "./ChatInput";
import { sendMessage } from "../../services/api";

function Chat() {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);

  async function handleSend(content) {
    if (!content?.trim() || loading) return;

    const userMessage = {
      role: "user",
      content,
    };

    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);

    try {
      const response = await sendMessage(content);

      const assistantMessage = {
        role: "assistant",
        content: response.message,
      };

      setMessages((prev) => [...prev, assistantMessage]);
    } catch (error) {
      console.error(error);
    } finally {
      setLoading(false);
    }
  }

  const isEmpty = messages.length === 0;

  return (
    <div className={`chat ${isEmpty ? "chat-empty" : ""}`}>
      {isEmpty ? (
        <div className="chat-welcome">
          <h1>Il tuo Second Brain</h1>

          <p>
            Fai domande, trova connessioni e trasforma i tuoi appunti
            in nuove idee.
          </p>
        </div>
      ) : (
        <MessageList messages={messages} />
      )}

      {loading && (
        <div className="thinking">
          <span />
          <span />
          <span />
          <small>Sto pensando</small>
        </div>
      )}

      <ChatInput onSend={handleSend} disabled={loading} />
    </div>
  );
}

export default Chat;
