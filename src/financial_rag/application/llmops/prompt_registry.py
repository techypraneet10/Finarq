"""Versioned Prompt Registry with lifecycle governance and safe rollback (Phase 4.12)."""

import hashlib
from dataclasses import dataclass, field
from enum import StrEnum


class PromptStatus(StrEnum):
    DRAFT = "draft"
    EVALUATED = "evaluated"
    APPROVED = "approved"
    ACTIVE = "active"
    RETIRED = "retired"


@dataclass
class PromptVersion:
    prompt_id: str
    version: str
    category: str
    template: str
    required_variables: tuple[str, ...]
    checksum: str
    status: PromptStatus = PromptStatus.DRAFT
    metadata: dict[str, str] = field(default_factory=dict)


class PromptRegistry:
    """Centralized prompt registry enforcing evaluation & approval before activation."""

    def __init__(self) -> None:
        self._versions: dict[str, list[PromptVersion]] = {}

    def register(
        self,
        prompt_id: str,
        version: str,
        category: str,
        template: str,
        required_variables: tuple[str, ...] = (),
        status: PromptStatus = PromptStatus.DRAFT,
    ) -> PromptVersion:
        checksum = hashlib.sha256(template.encode("utf-8")).hexdigest()[:16]
        pv = PromptVersion(
            prompt_id=prompt_id,
            version=version,
            category=category,
            template=template,
            required_variables=required_variables,
            checksum=checksum,
            status=status,
        )
        self._versions.setdefault(prompt_id, []).append(pv)
        return pv

    def approve_and_activate(self, prompt_id: str, version: str) -> PromptVersion:
        versions = self._versions.get(prompt_id, [])
        target = next((v for v in versions if v.version == version), None)
        if not target:
            raise ValueError(f"Prompt '{prompt_id}' version '{version}' not found.")
        if target.status not in (PromptStatus.EVALUATED, PromptStatus.APPROVED, PromptStatus.ACTIVE):
            raise ValueError(
                f"Prompt '{prompt_id}' v{version} must be evaluated or approved before activation."
            )
        for v in versions:
            if v.status == PromptStatus.ACTIVE and v.version != version:
                v.status = PromptStatus.APPROVED
        target.status = PromptStatus.ACTIVE
        return target

    def rollback(self, prompt_id: str, target_version: str) -> PromptVersion:
        """Roll back active prompt to a previously approved version."""
        versions = self._versions.get(prompt_id, [])
        target = next((v for v in versions if v.version == target_version), None)
        if not target:
            raise ValueError(f"Rollback target '{prompt_id}' v{target_version} not found.")
        if target.status not in (PromptStatus.APPROVED, PromptStatus.ACTIVE):
            raise ValueError("Can only roll back to a previously approved version.")
        for v in versions:
            if v.status == PromptStatus.ACTIVE and v.version != target_version:
                v.status = PromptStatus.RETIRED
        target.status = PromptStatus.ACTIVE
        return target

    def get_active(self, prompt_id: str) -> PromptVersion | None:
        for v in self._versions.get(prompt_id, []):
            if v.status == PromptStatus.ACTIVE:
                return v
        return None

    def list_prompts(self) -> list[dict[str, str]]:
        out: list[dict[str, str]] = []
        for versions in self._versions.values():
            for v in versions:
                out.append(
                    {
                        "prompt_id": v.prompt_id,
                        "version": v.version,
                        "category": v.category,
                        "checksum": v.checksum,
                        "status": v.status.value,
                    }
                )
        return out
