




"""





Repository for interacting with the Supabase backend.





"""








import logging
from typing import List, Optional
from uuid import UUID

from src.data.models import Envoi
from src.supabase_client import SupabaseClient, get_client


logger = logging.getLogger(__name__)








class SupabaseRepository:


    """





    A repository class for handling data operations with the Supabase backend.





    It provides an abstraction layer over the Supabase client for fetching and





    manipulating 'envois' data.





    """





    def __init__(self):


        """





        Initializes the repository, obtaining a Supabase client instance.





        """





        self.client: Optional[SupabaseClient] = None





        try:





            self.client = get_client()





        except Exception as e:





            logger.error("SupabaseRepository: Failed to get Supabase client: %s", e)





    def get_all_envois(self) -> List[Envoi]:


        """





        Retrieves all 'envois' from the Supabase table and maps them to Envoi models.











        Returns:





            A list of `Envoi` model instances.





        """





        if not self.client:





            logger.warning("Cannot get envois: Supabase client is not available.")





            return []





        try:





            logger.info("Fetching all records from 'envois' table.")





            data = self.client.rest_select(table="envois", order_by="created_at.desc")





            # Parse the list of dictionaries into a list of Envoi models





            envois = [Envoi.parse_obj(item) for item in data]





            logger.info(f"Successfully fetched and parsed {len(envois)} records.")





            return envois





        except Exception as e:





            logger.error("Failed to get all envois from Supabase: %s", e, exc_info=True)





            return []





    def get_envoi_by_id(self, envoi_id: UUID) -> Optional[Envoi]:


        """





        Retrieves a single 'envoi' by its ID.











        Args:





            envoi_id: The UUID of the envoi to retrieve.











        Returns:





            An `Envoi` model instance if found, otherwise None.





        """





        if not self.client:





            return None





        try:





            data = self.client.rest_select(


                table="envois", params={"id": f"eq.{envoi_id}"}, limit=1


            )





            if data:





                return Envoi.parse_obj(data[0])





            return None





        except Exception as e:





            logger.error(f"Failed to get envoi by id {envoi_id}: {e}")





            return None


