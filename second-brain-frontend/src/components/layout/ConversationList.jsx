// import {
//   useCallback,
//   useEffect,
//   useState,
// } from "react";

// import {
//   getConversations,
//   deleteConversation,
// } from "../../services/api";


// function ConversationList({
//   selectedConversationId,
//   onSelect,
//   onNew,
//   refreshVersion = 0,
// }) {
//   const [conversations, setConversations] =
//     useState([]);

//   const [loading, setLoading] =
//     useState(true);

//   const [error, setError] =
//     useState("");


//   // =========================================
//   // LOAD CONVERSATIONS
//   // =========================================

//   const loadConversations =
//     useCallback(async () => {
//       try {
//         setLoading(true);
//         setError("");

//         const data =
//           await getConversations();

//         setConversations(
//           Array.isArray(data)
//             ? data
//             : []
//         );
//       } catch (error) {
//         console.error(
//           "Errore caricamento conversazioni:",
//           error
//         );

//         setError(
//           "Impossibile caricare le conversazioni."
//         );
//       } finally {
//         setLoading(false);
//       }
//     }, []);


//   // =========================================
//   // INITIAL LOAD
//   // =========================================

//   useEffect(() => {
//     loadConversations();
//   }, [
//     loadConversations,
//     refreshVersion,
//   ]);


//   // =========================================
//   // DELETE
//   // =========================================

//   async function handleDelete(
//     event,
//     conversation
//   ) {
//     event.stopPropagation();

//     const title =
//       conversation.title?.trim() ||
//       "questa conversazione";

//     const confirmed =
//       window.confirm(
//         `Vuoi eliminare "${title}"?\n\nLa conversazione verrà eliminata definitivamente.`
//       );

//     if (!confirmed) {
//       return;
//     }

//     try {
//       await deleteConversation(
//         conversation.id
//       );

//       /*
//        * Se stiamo eliminando la conversazione
//        * attualmente aperta, torniamo alla
//        * nuova chat.
//        */
//       if (
//         selectedConversationId ===
//         conversation.id
//       ) {
//         onNew();
//       }

//       await loadConversations();

//     } catch (error) {
//       console.error(
//         "Errore eliminazione conversazione:",
//         error
//       );

//       setError(
//         "Impossibile eliminare la conversazione."
//       );
//     }
//   }


//   // =========================================
//   // RENDER
//   // =========================================

//   return (
//     <div className="sidebar-conversations">

//       {/* HEADER */}

//       <div className="sidebar-conversations-header">

//         <span className="sidebar-conversations-label">
//           Conversazioni
//         </span>

//         <button
//           type="button"
//           className="sidebar-new-chat"
//           onClick={onNew}
//           aria-label="Nuova conversazione"
//           title="Nuova conversazione"
//         >
//           +
//         </button>

//       </div>


//       {/* CONTENT */}

//       <div className="sidebar-conversations-list">

//         {loading ? (

//           <div className="sidebar-conversations-state">
//             Caricamento...
//           </div>

//         ) : error ? (

//           <div className="sidebar-conversations-error">

//             <span>
//               {error}
//             </span>

//             <button
//               type="button"
//               onClick={loadConversations}
//             >
//               Riprova
//             </button>

//           </div>

//         ) : conversations.length === 0 ? (

//           <div className="sidebar-conversations-state">
//             Nessuna conversazione
//           </div>

//         ) : (

//           conversations.map(
//             (conversation) => {

//               const active =
//                 conversation.id ===
//                 selectedConversationId;

//               return (
//                 <div
//                   key={conversation.id}
//                   className={
//                     `sidebar-conversation-item ${
//                       active
//                         ? "active"
//                         : ""
//                     }`
//                   }
//                 >

//                   {/* SELECT */}

//                   <button
//                     type="button"
//                     className="sidebar-conversation-select"
//                     onClick={() =>
//                       onSelect(
//                         conversation.id
//                       )
//                     }
//                     title={
//                       conversation.title ||
//                       "Nuova conversazione"
//                     }
//                   >

//                     <span className="sidebar-conversation-icon">
//                       ◦
//                     </span>

//                     <span className="sidebar-conversation-title">
//                       {conversation.title ||
//                         "Nuova conversazione"}
//                     </span>

//                   </button>


//                   {/* DELETE */}

//                   <button
//                     type="button"
//                     className="sidebar-conversation-delete"
//                     onClick={(event) =>
//                       handleDelete(
//                         event,
//                         conversation
//                       )
//                     }
//                     aria-label="Elimina conversazione"
//                     title="Elimina conversazione"
//                   >
//                     ×
//                   </button>

//                 </div>
//               );
//             }
//           )

//         )}

//       </div>

//     </div>
//   );
// }


// export default ConversationList;