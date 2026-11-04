import Chat from "../components/chat/Chat";

function ChatPage() {
  return (
    <div className="chat-page">
      <header className="chat-page-header">
        <h2>Chat</h2>
        <p>Cerca, collega e valorizza i tuoi pensieri.</p>
      </header>

      <Chat />
    </div>
  );
}

export default ChatPage;