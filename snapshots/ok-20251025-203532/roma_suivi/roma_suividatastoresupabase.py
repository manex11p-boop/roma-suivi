




from __future__ import annotations


"""Intà©gration Supabase Postgres."""








from typing import Iterable

from base import DataStoreBase

from supabase import Client

from ..models.shipment import Shipment
from ..models.user import User


class SupabaseDataStore(DataStoreBase):


    """Implà©mentation distante via Supabase REST."""





    def __init__(self, client: Client):





        self.client = client





    def connect(self) -> None:





        # Rien à  faire cà´tà© client, Supabase gà¨re le schà©ma





        return None





    def list_shipments(


        self, filters: dict[str, str] | None = None


    ) -> list[Shipment]:





        query = self.client.table("envois").select("*")





        if filters:





            for key, value in filters.items():





                query = query.ilike(key, f"%{value}%")





        response = query.execute()





        return [Shipment.from_dict(item) for item in response.data or []]





    def get_shipment(self, shipment_id: str) -> Shipment | None:





        response = (


            self.client.table("envois")


            .select("*")


            .eq("id", shipment_id)


            .limit(1)


            .execute()


        )





        data = response.data or []





        return Shipment.from_dict(data[0]) if data else None





    def upsert_shipment(self, shipment: Shipment) -> Shipment:





        self.client.table("envois").upsert(shipment.to_dict()).execute()





        return shipment





    def delete_shipment(self, shipment_id: str) -> None:





        self.client.table("envois").delete().eq("id", shipment_id).execute()





    def list_users(self) -> list[User]:





        response = (


            self.client.table("utilisateurs").select("*").eq("actif", True).execute()


        )





        return [User(**item) for item in response.data or []]





    def log_audit(


        self, objet: str, objet_id: str, action: str, par_user: str, details: dict


    ) -> None:





        self.client.table("audit_log").insert(


            {


                "objet": objet,


                "objet_id": objet_id,


                "action": action,


                "par_user": par_user,


                "details": details,


            }


        ).execute()





    def sync_changes(self, payloads: Iterable[dict]) -> None:





        for payload in payloads:





            mutation_type = payload.get("action")





            data = payload.get("data", {})





            if mutation_type == "delete":





                self.delete_shipment(data.get("id"))





            else:





                self.upsert_shipment(Shipment.from_dict(data))


