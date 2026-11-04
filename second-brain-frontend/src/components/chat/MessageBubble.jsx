function MessageBubble({ message }) {
  return (
    <div className={`message ${message.role}`}>
      <strong>
        {message.role === "user" ? "Tu" : "Second Brain"}
      </strong>

      <p>{message.content}</p>
    </div>
  );
}

export default MessageBubble;