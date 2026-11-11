"""Writes require a supervisor. A zero crib quantity is never an issue."""

from __future__ import annotations

from services.models import Person

APPROVER_GROUP = "SYN-SG-SUPERVISOR"


def can_approve(person: Person) -> bool:
    return APPROVER_GROUP in person.groups
