# -*- coding: utf-8 -*-
from __future__ import annotations
"""ModÃ¨le pour les utilisateurs et la gestion des rÃ´les."""


from dataclasses import dataclass
from datetime import datetime
from typing import Dict

ROLES = ("admin", "operateur", "lecture")


@dataclass
class User:
    """DÃ©crit un utilisateur authentifiÃ©."""

    id: str
    nom: str
    email: str
    role: str
    actif: bool
    created_at: datetime
    updated_at: datetime

    @property
    def peut_modifier(self) -> bool:
        """Renvoie True si l'utilisateur peut crÃ©er ou modifier des envois."""

        return self.role in {"admin", "operateur"}

    @property
    def est_admin(self) -> bool:
        """Indique si l'utilisateur est administrateur."""

        return self.role == "admin"

    def permissions(self) -> Dict[str, bool]:
        """Retourne la carte des permissions UI."""

        return {
            "creer": self.peut_modifier,
            "modifier": self.peut_modifier,
            "supprimer": self.role == "admin",
            "config": self.role == "admin",
            "lecture": True,
        }



