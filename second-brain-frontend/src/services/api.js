const API_URL = "http://localhost:8000";

async function handleResponse(response, errorMessage) {
  if (!response.ok) {
    let detail = "";

    try {
      detail = await response.text();
    } catch {
      detail = "";
    }

    if (detail) {
      console.error("Errore backend:", detail);
    }

    throw new Error(
      `${errorMessage} (${response.status})`
    );
  }

  if (response.status === 204) {
    return null;
  }

  return response.json();
}


// =========================================================
// CHAT
// =========================================================

export async function sendMessage(
  message,
  conversationId = null
) {
  const response = await fetch(`${API_URL}/chat`, {
    method: "POST",

    headers: {
      "Content-Type": "application/json",
    },

    body: JSON.stringify({
      message,
      conversation_id: conversationId,
    }),
  });

  return handleResponse(
    response,
    "Errore durante l'invio del messaggio"
  );
}


// =========================================================
// CONVERSATIONS
// =========================================================

export async function getConversations() {
  const response = await fetch(
    `${API_URL}/conversations`
  );

  return handleResponse(
    response,
    "Errore durante il recupero delle conversazioni"
  );
}


export async function getConversationMessages(
  conversationId
) {
  const response = await fetch(
    `${API_URL}/conversations/${conversationId}/messages`
  );

  return handleResponse(
    response,
    "Errore durante il recupero dei messaggi"
  );
}


export async function updateConversationTitle(
  conversationId,
  title
) {
  const response = await fetch(
    `${API_URL}/conversations/${conversationId}`,
    {
      method: "PATCH",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        title,
      }),
    }
  );

  return handleResponse(
    response,
    "Errore durante la modifica della conversazione"
  );
}


export async function deleteConversation(
  conversationId
) {
  const response = await fetch(
    `${API_URL}/conversations/${conversationId}`,
    {
      method: "DELETE",
    }
  );

  return handleResponse(
    response,
    "Errore durante l'eliminazione della conversazione"
  );
}


// =========================================================
// JOURNAL
// =========================================================

export async function getJournalEntries() {
  const response = await fetch(
    `${API_URL}/journal`
  );

  return handleResponse(
    response,
    "Errore durante il recupero del journal"
  );
}


export async function getJournalEntry(id) {
  const response = await fetch(
    `${API_URL}/journal/${id}`
  );

  return handleResponse(
    response,
    "Errore durante il recupero della nota"
  );
}


export async function createJournalEntry(
  title,
  content
) {
  const response = await fetch(
    `${API_URL}/journal`,
    {
      method: "POST",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        title,
        content,
      }),
    }
  );

  return handleResponse(
    response,
    "Errore durante la creazione della nota"
  );
}


export async function updateJournalEntry(
  id,
  title,
  content
) {
  const response = await fetch(
    `${API_URL}/journal/${id}`,
    {
      method: "PUT",

      headers: {
        "Content-Type": "application/json",
      },

      body: JSON.stringify({
        title,
        content,
      }),
    }
  );

  return handleResponse(
    response,
    "Errore durante la modifica della nota"
  );
}


export async function deleteJournalEntry(id) {
  const response = await fetch(
    `${API_URL}/journal/${id}`,
    {
      method: "DELETE",
    }
  );

  return handleResponse(
    response,
    "Errore durante l'eliminazione della nota"
  );
}