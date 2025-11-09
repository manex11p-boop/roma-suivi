




"""





Service for synchronizing 'envois' data with Supabase.





"""








import logging
from datetime import datetime
from typing import List
from uuid import UUID

from src.data.models import Envoi
from src.supabase_client import SupabaseClient, get_client


logger = logging.getLogger(__name__)








class EnvoisSyncService:


    """





    A service to handle the synchronization of shipment (envoi) data





    between the local application and the Supabase backend.





    """





    def __init__(self):


        """





        Initializes the sync service, obtaining a Supabase client instance.





        """





        self.supabase_client: SupabaseClient | None = None





        try:





            self.supabase_client = get_client()





        except Exception as e:





            logger.error("EnvoisSyncService: Failed to get Supabase client: %s", e)





            self.supabase_client = None





    def upsert_envois(self, envois: List[Envoi]) -> bool:


        """





        Upserts a list of Envoi objects to the Supabase 'envois' table.











        This method converts the Pydantic models to dictionaries and uses the





        Supabase client's generic `rest_upsert` functionality.











        Args:





            envois: A list of `Envoi` model instances to be upserted.











        Returns:





            True if the upsert operation was successful, False otherwise.





        """





        if not self.supabase_client:





            logger.error("Cannot upsert envois: Supabase client is not available.")





            return False





        if not envois:





            logger.info("upsert_envois called with an empty list. Nothing to do.")





            return True





        try:





            # Convert Pydantic models to a list of dictionaries





            payload = []





            for envoi in envois:





                envoi_dict = envoi.dict(by_alias=True)





                # Convert UUID and datetime objects to strings for JSON serialization





                for key, value in envoi_dict.items():





                    if isinstance(value, UUID) or isinstance(value, datetime):





                        envoi_dict[key] = str(value)





                payload.append(envoi_dict)





            logger.info(f"Upserting {len(payload)} records to 'envois' table.")





            # Use the generic rest_upsert method from the client





            self.supabase_client.rest_upsert(table="envois", payload=payload)





            logger.info("Successfully upserted records.")





            return True





        except Exception as e:





            logger.error("Failed to upsert envois to Supabase: %s", e, exc_info=True)





            return False


