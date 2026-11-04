import { useState } from "react";

import Sidebar from "./components/layout/Sidebar";

import ChatPage from "./pages/ChatPage";
import JournalPage from "./pages/JournalPage";


function App() {
  const [page, setPage] =
    useState("chat");

  const [
    selectedConversationId,
    setSelectedConversationId,
  ] = useState(null);

  const [
    conversationsVersion,
    setConversationsVersion,
  ] = useState(0);


  // =========================
  // CAMBIO PAGINA
  // =========================

  function handleChangePage(nextPage) {
    setPage(nextPage);
  }


  // =========================
  // SELEZIONE CONVERSAZIONE
  // =========================

  function handleSelectConversation(
    conversationId
  ) {
    setSelectedConversationId(
      conversationId
    );

    setPage("chat");
  }


  // =========================
  // NUOVA CONVERSAZIONE
  // =========================

  function handleNewConversation() {
    setSelectedConversationId(null);

    setPage("chat");
  }


  // =========================
  // REFRESH SIDEBAR
  // =========================

  function refreshConversations() {
    setConversationsVersion(
      (current) => current + 1
    );
  }


  return (
    <div className="app">

      <Sidebar
        page={page}
        onChangePage={handleChangePage}

        selectedConversationId={
          selectedConversationId
        }

        onSelectConversation={
          handleSelectConversation
        }

        onNewConversation={
          handleNewConversation
        }

        conversationsVersion={
          conversationsVersion
        }
      />


      <main className="content">

        {page === "chat" && (
          <ChatPage
            conversationId={
              selectedConversationId
            }

            onConversationSelected={
              setSelectedConversationId
            }

            onConversationsChanged={
              refreshConversations
            }
          />
        )}


        {page === "journal" && (
          <JournalPage />
        )}

      </main>

    </div>
  );
}


export default App;