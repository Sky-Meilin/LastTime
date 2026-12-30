"""Lokale Governance-Prüfung. Ohne gültige Richtlinie wird abgelehnt."""
import json
from pathlib import Path


class GovernanceGateManager:
    def __init__(self, policy_path=None):
        self.policy_path = Path(policy_path) if policy_path else Path(__file__).with_name("governance_policy.json")

    def validate_gate(self, action_id: str, payload: dict) -> dict:
        if not isinstance(action_id, str) or not action_id or not isinstance(payload, dict):
            raise ValueError("Ungültige Anfrage")
        try:
            policy = json.loads(self.policy_path.read_text(encoding="utf-8"))
            allowed = policy.get("allowed_actions")
            if not isinstance(allowed, list) or not all(isinstance(item, str) for item in allowed):
                raise ValueError("Ungültige Richtlinie")
        except (OSError, ValueError, AttributeError):
            return {"decision": "deny", "reason": "policy_unavailable"}
        if action_id not in allowed:
            return {"decision": "deny", "reason": "action_not_allowed"}
        return {"decision": "allow", "reason": "explicit_allowlist"}
