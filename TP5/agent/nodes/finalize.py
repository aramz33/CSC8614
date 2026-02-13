# TP5/agent/nodes/finalize.py
import re
from typing import List

from TP5.agent.logger import log_event
from TP5.agent.state import AgentState

RE_CIT = re.compile(r"\[(doc_\d+)\]")


def _extract_citations(text: str) -> List[str]:
    return sorted(set(RE_CIT.findall(text or "")))


def finalize(state: AgentState) -> AgentState:
    log_event(state.run_id, "node_start", {"node": "finalize"})

    if not state.budget.can_step():
        log_event(state.run_id, "node_end", {"node": "finalize", "status": "budget_exceeded"})
        return state
    state.budget.steps_used += 1

    intent = state.decision.intent

    if intent == "reply":
        cits = _extract_citations(state.draft_v1)
        state.final_kind = "reply"
        if cits:
            state.final_text = state.draft_v1.strip() + "\n\nSources: " + " ".join(f"[{c}]" for c in cits)
        else:
            state.final_text = state.draft_v1.strip() or "Je ne dispose pas d'informations suffisantes. Merci de contacter le service concerné."

    elif intent == "ask_clarification":
        state.final_kind = "clarification"
        state.final_text = state.draft_v1.strip() or "Pourriez-vous préciser votre demande ?"

    elif intent == "escalate":
        state.final_kind = "handoff"
        state.actions.append({
            "type": "handoff_packet",
            "run_id": state.run_id,
            "email_id": state.email_id,
            "summary": f"Escalade requise pour l'email {state.email_id} : {state.subject}",
            "evidence_ids": [d.doc_id for d in state.evidence],
        })
        state.final_text = "Votre demande nécessite une validation humaine. Je transmets avec un résumé et les sources."

    else:
        state.final_kind = "ignore"
        state.final_text = "Email hors périmètre, aucune action requise."

    log_event(state.run_id, "node_end", {"node": "finalize", "status": "ok", "final_kind": state.final_kind})
    return state