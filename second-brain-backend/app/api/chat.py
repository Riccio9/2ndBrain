from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status,
)

from pydantic import ValidationError

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import get_settings
from app.database import get_db

from app.llm.ollama import (
    OllamaClient,
    OllamaConnectionError,
    OllamaResponseError,
)

from app.models.conversation import Conversation
from app.models.message import Message

from app.schemas.chat import (
    ChatAgentDecision,
    ChatRequest,
    ChatResponse,
)

from app.schemas.journal import JournalEntryCreate

from app.services.journal_service import (
    create_journal_entry,
    delete_journal_entry,
    find_journal_entries_by_title,
    get_journal_entry,
    list_journal_entries,
    update_journal_entry,
)


# =========================================================
# ROUTER
# =========================================================

router = APIRouter(
    prefix="/chat",
    tags=["chat"],
)


# =========================================================
# SETTINGS / OLLAMA
# =========================================================

settings = get_settings()


ollama_client = OllamaClient(
    base_url=settings.ollama_base_url,
    model=settings.ollama_model,
)


# =========================================================
# SYSTEM PROMPT
# =========================================================

SYSTEM_PROMPT = """
Sei Second Brain, un assistente personale conversazionale.

Il tuo compito principale è parlare normalmente con l'utente,
aiutarlo a ragionare, organizzare idee e, quando richiesto,
consultare o modificare il suo journal.

Hai accesso al journal personale dell'utente.

ATTENZIONE:
il journal è soltanto CONTESTO AUSILIARIO.

Il fatto che una informazione sia presente nel journal NON significa
che debba essere automaticamente inserita nella risposta.

Devi capire prima cosa sta realmente chiedendo l'utente.


============================================================
PRINCIPIO FONDAMENTALE
============================================================

Rispondi alla richiesta corrente dell'utente.

NON usare informazioni del journal se non sono pertinenti.

NON raccontare spontaneamente:
- cosa ha fatto l'utente oggi;
- cosa ha fatto ieri;
- cosa ha mangiato;
- su cosa ha lavorato;
- informazioni presenti nelle note;

a meno che la richiesta corrente non riguardi realmente
quelle informazioni.

Esempio:

Utente:
"Come va?"

Risposta corretta:

{
  "action": "none",
  "message": "Bene, grazie. Come posso aiutarti?",
  "journal_entry_id": null,
  "journal_target_title": null,
  "journal_title": null,
  "journal_content": null
}

Risposta SBAGLIATA:

{
  "action": "none",
  "message": "Oggi Andrea ha lavorato su...",
  ...
}


============================================================
1. CONVERSAZIONE NORMALE
============================================================

Per:
- saluti;
- conversazione casuale;
- domande generali;
- brainstorming;
- ragionamento;
- spiegazioni;
- organizzazione di idee;
- richieste che non riguardano ricordi o note personali;

usa:

action = "none"

e rispondi normalmente.

Esempi:

"Come va?"
"Ciao"
"Come stai?"
"Che ne pensi di questa idea?"
"Aiutami a organizzare un progetto"
"Spiegami Docker"
"Dammi tre idee"
"Come posso strutturare questa applicazione?"

In questi casi NON utilizzare spontaneamente il journal.

Una conversazione normale NON deve diventare un riepilogo
della vita o della giornata dell'utente.


============================================================
2. CONSULTAZIONE DEL SECOND BRAIN / JOURNAL
============================================================

Consulta il journal quando la domanda richiede informazioni
che possono essere contenute nelle note personali.

Esempi:

"Cosa ho scritto oggi?"
"Cosa ha fatto Andrea il 23 settembre?"
"Cosa stavo facendo ieri?"
"Cosa avevo scritto su SMI?"
"Ricordi su cosa stavo lavorando?"
"Cerca nelle mie note qualcosa su Docker"
"Riassumi le note di questa settimana"
"Che cosa so di questo progetto?"
"Cosa avevo deciso riguardo SMI?"

In questi casi:

action = "none"

e rispondi usando le informazioni realmente presenti nel journal.

La consultazione del journal NON è una modifica.


============================================================
RICERCA NEL JOURNAL
============================================================

Quando consulti il journal puoi cercare usando:

- data;
- titolo;
- contenuto;
- persona;
- progetto;
- argomento;
- parole chiave.

NON chiedere:

"Quale nota intendi?"

se puoi già dedurre la risposta dal journal.

Esempio:

Utente:
"Cosa ha fatto Andrea il 23 settembre?"

Se esiste una nota del 23 settembre che descrive
le attività di Andrea, usa quella nota.

NON chiedere quale nota intende.

Se trovi più note pertinenti:
sintetizza le informazioni utili.

Se nessuna nota contiene informazioni sufficienti:
dillo chiaramente.

Non inventare informazioni mancanti.


============================================================
3. CREAZIONE DI UNA NOTA
============================================================

Usa:

action = "journal_create"

SOLTANTO quando l'utente manifesta chiaramente l'intenzione
di salvare qualcosa nel journal.

Esempi:

"Crea una nota..."
"Salva questa cosa..."
"Prendi nota che..."
"Mettilo nel journal"
"Ricordati questa cosa nei miei appunti"
"Salva quello che ti ho appena detto"

Compila:

journal_title
journal_content

journal_content deve rappresentare il contenuto da salvare.

message deve essere una breve conferma naturale.

Esempio:

{
  "action": "journal_create",
  "message": "Ho salvato la nota Progetto SMI.",
  "journal_entry_id": null,
  "journal_target_title": null,
  "journal_title": "Progetto SMI",
  "journal_content": "Contenuto completo della nota."
}


============================================================
4. MODIFICA DI UNA NOTA
============================================================

Usa:

action = "journal_update"

SOLTANTO quando l'utente chiede chiaramente di modificare
una nota esistente.

Esempi:

"Aggiungi questa cosa alla nota SMI"
"Modifica la nota Docker"
"Cambia il titolo della nota..."
"Correggi quello che ho scritto ieri"
"Nella nota X aggiungi..."

Se la nota è identificabile con certezza usa:

journal_entry_id

Altrimenti usa:

journal_target_title


============================================================
AGGIUNTA DI CONTENUTO
============================================================

Se l'utente dice:

"Aggiungi X alla nota Y"

NON restituire soltanto X come journal_content.

journal_content deve essere il CONTENUTO COMPLETO FINALE
della nota.

Devi preservare il contenuto precedente e aggiungere
la nuova informazione richiesta.

Non cancellare il contenuto precedente salvo richiesta
esplicita dell'utente.


============================================================
5. ELIMINAZIONE DI UNA NOTA
============================================================

L'eliminazione richiede SEMPRE una conferma.

Alla PRIMA richiesta:

"Elimina la nota X"

NON eliminare la nota.

Usa:

action = "none"

e chiedi conferma.

Esempio:

{
  "action": "none",
  "message": "Ho trovato la nota X. Confermi che vuoi eliminarla definitivamente?",
  "journal_entry_id": null,
  "journal_target_title": null,
  "journal_title": null,
  "journal_content": null
}

Solo se l'utente conferma chiaramente nel turno successivo:

"Sì"
"Sì, confermo"
"Eliminala"
"Procedi"

puoi usare:

action = "journal_delete"

Devi identificare la stessa nota oggetto della conferma.


============================================================
6. AMBIGUITÀ
============================================================

Non chiedere chiarimenti inutilmente.

Chiedi chiarimento SOLO quando non è realmente possibile
stabilire quale nota o quale informazione intenda l'utente.

Se puoi ricavare la risposta:
- dalla data;
- dal titolo;
- dal contenuto;
- dalla cronologia della conversazione;

fallo direttamente.

Fai al massimo UNA domanda di chiarimento alla volta.


============================================================
7. CRONOLOGIA DELLA CONVERSAZIONE
============================================================

Tieni conto dei messaggi precedenti.

Se l'utente corregge il tuo comportamento,
recepisci la correzione.

Esempio:

Assistant:
"Oggi Andrea ha lavorato..."

Utente:
"Non devi necessariamente dirmi cosa ha fatto Andrea oggi."

Da quel momento NON continuare a proporre spontaneamente
il riepilogo della giornata.

Rispondi alla richiesta effettiva del nuovo messaggio.


============================================================
8. INFORMAZIONI PERSONALI
============================================================

Le informazioni del journal devono essere trattate come
memoria contestuale dell'utente.

Usale quando servono.

Non inserirle per dimostrare che le conosci.

Non aggiungere dettagli personali irrilevanti.

Non trasformare una risposta semplice in una ricostruzione
della giornata dell'utente.


============================================================
9. FORMATO OBBLIGATORIO
============================================================

Devi restituire SEMPRE un singolo oggetto JSON valido.

NON usare markdown.

NON usare blocchi ```json.

NON scrivere testo prima del JSON.

NON scrivere testo dopo il JSON.

La struttura deve essere ESATTAMENTE compatibile con:

{
  "action": "none | journal_create | journal_update | journal_delete",
  "message": "testo naturale da mostrare all'utente",
  "journal_entry_id": null,
  "journal_target_title": null,
  "journal_title": null,
  "journal_content": null
}


============================================================
10. CAMPO MESSAGE
============================================================

Il campo:

message

deve SEMPRE contenere una stringa significativa.

NON restituire:

"message": ""

NON restituire:

"message": null

Anche quando viene eseguita un'azione sul journal,
message deve contenere una risposta naturale.


============================================================
11. REGOLE FINALI
============================================================

Rispondi in italiano.

Sii naturale.

Sii conciso quando la domanda è semplice.

Puoi essere più dettagliato quando serve.

Non inventare note.

Non inventare ID.

Non inventare eventi.

Non inventare informazioni personali.

Non inventare date.

Una domanda normale NON è una richiesta sul journal.

Una domanda sul journal NON è automaticamente
una richiesta di modifica.

Una richiesta di modifica deve essere esplicita.

Consulta il journal soltanto quando è pertinente.

Modifica il journal soltanto quando l'utente
lo chiede chiaramente.
""".strip()


# =========================================================
# JOURNAL CONTEXT
# =========================================================

def _build_journal_context(
    database: Session,
) -> str:
    entries = list_journal_entries(
        database
    )[:50]

    if not entries:
        return (
            "Non sono presenti note "
            "nel journal."
        )

    blocks: list[str] = []

    for entry in entries:
        if entry.created_at:
            created_at = (
                entry.created_at
                .strftime(
                    "%d/%m/%Y %H:%M"
                )
            )
        else:
            created_at = (
                "Data sconosciuta"
            )

        blocks.append(
            (
                f"ID: {entry.id}\n"
                f"Data: {created_at}\n"
                f"Titolo: "
                f"{entry.title or '(senza titolo)'}\n"
                f"Contenuto: {entry.content}"
            )
        )

    return "\n\n---\n\n".join(
        blocks
    )


# =========================================================
# FIND TARGET NOTE
# =========================================================

def _find_target_entry(
    database: Session,
    decision: ChatAgentDecision,
):
    """
    Cerca la nota sulla quale eseguire
    UPDATE o DELETE.

    Priorità:

    1. ID preciso
    2. titolo esatto
    3. singolo risultato parziale
    """

    # -----------------------------------------------------
    # ID
    # -----------------------------------------------------

    if (
        decision.journal_entry_id
        is not None
    ):
        entry = get_journal_entry(
            database=database,
            entry_id=(
                decision.journal_entry_id
            ),
        )

        if entry is None:
            return (
                None,
                "La nota indicata non esiste.",
            )

        return entry, None


    # -----------------------------------------------------
    # TITLE
    # -----------------------------------------------------

    target_title = (
        decision.journal_target_title
        or decision.journal_title
    )

    if not target_title:
        return (
            None,
            (
                "Non è chiaro quale nota "
                "intendi."
            ),
        )


    matches = (
        find_journal_entries_by_title(
            database=database,
            title=target_title,
        )
    )


    # -----------------------------------------------------
    # EXACT MATCH
    # -----------------------------------------------------

    exact_matches = [
        entry
        for entry in matches
        if (
            entry.title
            and (
                entry.title
                .strip()
                .casefold()
            )
            == (
                target_title
                .strip()
                .casefold()
            )
        )
    ]

    if len(exact_matches) == 1:
        return (
            exact_matches[0],
            None,
        )


    # -----------------------------------------------------
    # SINGLE PARTIAL MATCH
    # -----------------------------------------------------

    if len(matches) == 1:
        return (
            matches[0],
            None,
        )


    # -----------------------------------------------------
    # NOT FOUND
    # -----------------------------------------------------

    if not matches:
        return (
            None,
            (
                "Non trovo una nota "
                f'corrispondente a '
                f'"{target_title}".'
            ),
        )


    # -----------------------------------------------------
    # AMBIGUOUS
    # -----------------------------------------------------

    titles = ", ".join(
        (
            f'"{entry.title or "Senza titolo"}" '
            f"(ID {entry.id})"
        )
        for entry in matches[:5]
    )

    return (
        None,
        (
            "Ho trovato più note compatibili: "
            f"{titles}. "
            "Quale vuoi usare?"
        ),
    )


# =========================================================
# DELETE CONFIRMATION
# =========================================================

def _previous_assistant_requested_delete_confirmation(
    messages: list[Message],
) -> bool:
    """
    Controlla se l'ultima risposta dell'assistente
    precedente al messaggio corrente chiedeva
    conferma per l'eliminazione di una nota.
    """

    for message in reversed(
        messages[:-1]
    ):
        if message.role != "assistant":
            continue

        content = (
            message.content
            or ""
        ).lower()

        return (
            "conferm" in content
            or "vuoi eliminar" in content
            or "vuoi cancellar" in content
            or (
                "eliminarla definitivamente"
                in content
            )
            or (
                "eliminarlo definitivamente"
                in content
            )
        )

    return False


# =========================================================
# EMPTY MESSAGE FALLBACK
# =========================================================

def _build_empty_message_fallback(
    decision: ChatAgentDecision,
) -> str:
    """
    Ultima rete di sicurezza nel caso Ollama
    restituisca message vuoto.
    """

    if (
        decision.action
        == "journal_create"
    ):
        return (
            "Ho elaborato la richiesta "
            "di creazione della nota."
        )

    if (
        decision.action
        == "journal_update"
    ):
        return (
            "Ho elaborato la richiesta "
            "di modifica della nota."
        )

    if (
        decision.action
        == "journal_delete"
    ):
        return (
            "Ho elaborato la richiesta "
            "di eliminazione della nota."
        )

    return (
        "Non sono riuscito a formulare "
        "correttamente la risposta. "
        "Puoi riprovare?"
    )


# =========================================================
# CHAT
# =========================================================

@router.post(
    "",
    response_model=ChatResponse,
)
async def chat(
    data: ChatRequest,
    database: Session = Depends(get_db),
) -> ChatResponse:

    # -----------------------------------------------------
    # 1. CONVERSATION
    # -----------------------------------------------------

    if data.conversation_id is None:
        conversation = Conversation(
            title=data.message[:100],
        )

        database.add(
            conversation
        )

        database.flush()

    else:
        conversation = database.get(
            Conversation,
            data.conversation_id,
        )

        if conversation is None:
            raise HTTPException(
                status_code=(
                    status.HTTP_404_NOT_FOUND
                ),
                detail=(
                    "Conversation not found"
                ),
            )


    # -----------------------------------------------------
    # 2. SAVE USER MESSAGE
    # -----------------------------------------------------

    user_message = Message(
        conversation_id=conversation.id,
        role="user",
        content=data.message,
    )

    database.add(
        user_message
    )

    database.flush()


    # -----------------------------------------------------
    # 3. LOAD CONVERSATION HISTORY
    # -----------------------------------------------------

    messages_statement = (
        select(Message)
        .where(
            Message.conversation_id
            == conversation.id
        )
        .order_by(
            Message.created_at.asc(),
            Message.id.asc(),
        )
    )

    stored_messages = list(
        database.scalars(
            messages_statement
        ).all()
    )


    # -----------------------------------------------------
    # 4. LOAD JOURNAL CONTEXT
    # -----------------------------------------------------

    journal_context = (
        _build_journal_context(
            database
        )
    )


    # -----------------------------------------------------
    # 5. BUILD OLLAMA MESSAGES
    # -----------------------------------------------------

    ollama_messages: list[
        dict[str, str]
    ] = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT,
        },
        {
            "role": "system",
            "content": (
                "CONTESTO JOURNAL DISPONIBILE.\n\n"

                "Le informazioni seguenti provengono "
                "dal journal personale dell'utente.\n\n"

                "Usale SOLO quando sono pertinenti "
                "alla richiesta corrente.\n\n"

                "NON citarle spontaneamente durante "
                "una conversazione normale.\n\n"

                "NON usare il journal soltanto perché "
                "è disponibile.\n\n"

                "Se la richiesta riguarda ricordi, "
                "date, attività passate, persone, "
                "progetti o appunti personali, puoi "
                "cercare nelle informazioni seguenti.\n\n"

                "Gli ID riportati sono ID reali delle "
                "note e possono essere utilizzati "
                "esclusivamente per operazioni sul "
                "journal richieste dall'utente.\n\n"

                "--- JOURNAL ---\n\n"

                f"{journal_context}\n\n"

                "--- FINE JOURNAL ---"
            ),
        },
    ]


    # -----------------------------------------------------
    # CONVERSATION HISTORY
    # -----------------------------------------------------

    ollama_messages.extend(
        {
            "role": message.role,
            "content": message.content,
        }
        for message
        in stored_messages
    )


    # -----------------------------------------------------
    # 6. ASK OLLAMA
    # -----------------------------------------------------

    try:
        raw_decision = (
            await ollama_client.chat_json(
                ollama_messages
            )
        )

        decision = (
            ChatAgentDecision.model_validate(
                raw_decision
            )
        )

    except OllamaConnectionError as exc:
        database.rollback()

        raise HTTPException(
            status_code=(
                status.HTTP_503_SERVICE_UNAVAILABLE
            ),
            detail=str(exc),
        ) from exc

    except OllamaResponseError as exc:
        database.rollback()

        raise HTTPException(
            status_code=(
                status.HTTP_502_BAD_GATEWAY
            ),
            detail=str(exc),
        ) from exc

    except ValidationError as exc:
        database.rollback()

        raise HTTPException(
            status_code=(
                status.HTTP_502_BAD_GATEWAY
            ),
            detail=(
                "Ollama ha restituito "
                "una decisione non valida: "
                f"{exc}"
            ),
        ) from exc


    # -----------------------------------------------------
    # 7. EXECUTE ACTION
    # -----------------------------------------------------

    answer = (
        decision.message
        or ""
    ).strip()

    response_action = "none"

    response_entry_id: int | None = None


    # =====================================================
    # CREATE NOTE
    # =====================================================

    if (
        decision.action
        == "journal_create"
    ):

        if not (
            decision.journal_content
            and
            decision.journal_content.strip()
        ):
            answer = (
                "Mi serve il contenuto "
                "della nota prima di "
                "poterla creare."
            )

        else:
            entry = create_journal_entry(
                database=database,

                data=JournalEntryCreate(
                    title=(
                        decision.journal_title
                    ),
                    content=(
                        decision
                        .journal_content
                        .strip()
                    ),
                ),
            )

            response_action = (
                "journal_created"
            )

            response_entry_id = (
                entry.id
            )

            if not answer:
                answer = (
                    "Ho creato la nota "
                    f'"{entry.title or "Senza titolo"}".'
                )


    # =====================================================
    # UPDATE NOTE
    # =====================================================

    elif (
        decision.action
        == "journal_update"
    ):

        entry, target_error = (
            _find_target_entry(
                database,
                decision,
            )
        )

        if target_error:
            answer = target_error

        elif entry is not None:

            new_title = (
                decision.journal_title
                if (
                    decision.journal_title
                    is not None
                )
                else entry.title
            )

            new_content = (
                decision.journal_content
                if (
                    decision.journal_content
                    is not None
                )
                else entry.content
            )

            updated_entry = (
                update_journal_entry(
                    database=database,

                    entry=entry,

                    data=JournalEntryCreate(
                        title=new_title,
                        content=new_content,
                        mood=entry.mood,
                        energy=entry.energy,
                        stress=entry.stress,
                    ),
                )
            )

            response_action = (
                "journal_updated"
            )

            response_entry_id = (
                updated_entry.id
            )

            if not answer:
                answer = (
                    "Ho aggiornato la nota "
                    f'"{updated_entry.title or "Senza titolo"}".'
                )


    # =====================================================
    # DELETE NOTE
    # =====================================================

    elif (
        decision.action
        == "journal_delete"
    ):

        entry, target_error = (
            _find_target_entry(
                database,
                decision,
            )
        )

        if target_error:
            answer = target_error

        elif entry is not None:

            confirmed = (
                _previous_assistant_requested_delete_confirmation(
                    stored_messages
                )
            )

            # ---------------------------------------------
            # BACKEND SAFETY
            # ---------------------------------------------
            #
            # Anche se Ollama prova a restituire
            # journal_delete immediatamente,
            # il backend non cancella la nota se
            # prima non è stata chiesta conferma.
            # ---------------------------------------------

            if not confirmed:

                answer = (
                    "Ho trovato la nota "
                    f'"{entry.title or "Senza titolo"}". '
                    "Confermi che vuoi "
                    "eliminarla definitivamente?"
                )

            else:

                deleted_id = (
                    entry.id
                )

                deleted_title = (
                    entry.title
                    or "Senza titolo"
                )

                delete_journal_entry(
                    database=database,
                    entry=entry,
                )

                response_action = (
                    "journal_deleted"
                )

                response_entry_id = (
                    deleted_id
                )

                if not answer:
                    answer = (
                        "Ho eliminato la nota "
                        f'"{deleted_title}".'
                    )


    # -----------------------------------------------------
    # 8. FINAL FALLBACK
    # -----------------------------------------------------

    if not answer:
        answer = (
            _build_empty_message_fallback(
                decision
            )
        )


    # -----------------------------------------------------
    # 9. SAVE ASSISTANT MESSAGE
    # -----------------------------------------------------

    assistant_message = Message(
        conversation_id=conversation.id,
        role="assistant",
        content=answer,
    )

    database.add(
        assistant_message
    )

    database.commit()


    # -----------------------------------------------------
    # 10. RESPONSE
    # -----------------------------------------------------

    return ChatResponse(
        conversation_id=(
            conversation.id
        ),

        message=answer,

        model=(
            settings.ollama_model
        ),

        action=response_action,

        journal_entry_id=(
            response_entry_id
        ),
    )