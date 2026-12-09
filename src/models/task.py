"""Team task management domain data models.

Strictly conforms to the ontology SSOT defined in:
- ontology/core.ttl
- ontology/domains/task-management.ttl
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import re

_EMAIL_PATTERN = re.compile(
    r"\A(?!\.)(?!.*\.\.)[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]{1,64}(?<!\.)"
    r"@[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
    r"(?:\.[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+\Z"
)


def _validate_non_empty_str(value: object, field_name: str) -> str:
    """Validate that a value is a non-empty, non-whitespace string."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a str, got {type(value).__name__}.")
    if not value.strip():
        raise ValueError(f"{field_name} must not be empty or whitespace.")
    return value


def _validate_email(value: object) -> str:
    """Validate that a value is a syntactically valid email string."""
    if not isinstance(value, str):
        raise TypeError(f"Member.email must be a str, got {type(value).__name__}.")
    if not value.strip() or not _EMAIL_PATTERN.fullmatch(value):
        raise ValueError(f"Member.email must be a valid email address: {value!r}.")
    return value


class TaskStatus(str, Enum):
    """업무의 진행 상태를 나타내는 열거형 값 객체 (ex:TaskStatus)."""

    PENDING = "대기"
    IN_PROGRESS = "진행중"
    COMPLETED = "완료"


@dataclass
class Member:
    """팀 내에서 업무를 배정받아 수행하는 담당자 (ex:Member)."""

    name: str
    email: str

    def __setattr__(self, attr: str, value: object) -> None:
        if attr == "name":
            _validate_non_empty_str(value, "Member.name")
        elif attr == "email":
            _validate_email(value)
        super().__setattr__(attr, value)


@dataclass
class Task:
    """팀 내에서 관리되고 추적되는 개별 업무 항목 (ex:Task).

    Ontology relation:
        Task --(ex:assignedTo / ex:assignee)--> Member (N:1, 필수)
    """

    title: str
    assignee: Member
    status: TaskStatus = TaskStatus.PENDING

    def __setattr__(self, attr: str, value: object) -> None:
        if attr == "title":
            _validate_non_empty_str(value, "Task.title")
        elif attr == "assignee":
            if not isinstance(value, Member):
                raise TypeError(
                    f"Task.assignee must be a Member instance, got {type(value).__name__}."
                )
        elif attr == "status":
            if not isinstance(value, TaskStatus):
                allowed = ", ".join(s.value for s in TaskStatus)
                raise ValueError(
                    f"Task.status must be a TaskStatus member ({allowed}), got {value!r}."
                )
        super().__setattr__(attr, value)

    @property
    def assignedTo(self) -> Member:
        """Ontology relation alias for ex:assignedTo (equivalent to ex:assignee)."""
        return self.assignee
