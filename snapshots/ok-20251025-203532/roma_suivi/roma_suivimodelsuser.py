




from __future__ import annotations


"""Modà¨le pour les utilisateurs et la gestion des rà´les."""








from dataclasses import dataclass
from datetime import datetime


ROLES = ("admin", "operateur", "lecture")








@dataclass


class User:


    """Dà©crit un utilisateur authentifià©."""





    id: str





    nom: str





    email: str





    role: str





    actif: bool





    created_at: datetime





    updated_at: datetime





    @property


    def peut_modifier(self) -> bool:


        """Renvoie True si l'utilisateur peut crà©er ou modifier des envois."""





        return self.role in {"admin", "operateur"}





    @property


    def est_admin(self) -> bool:


        """Indique si l'utilisateur est administrateur."""





        return self.role == "admin"





    def permissions(self) -> dict[str, bool]:


        """Retourne la carte des permissions UI."""





        return {


            "creer": self.peut_modifier,


            "modifier": self.peut_modifier,


            "supprimer": self.role == "admin",


            "config": self.role == "admin",


            "lecture": True,


        }


