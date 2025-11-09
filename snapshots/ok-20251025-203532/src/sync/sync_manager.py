




import logging
from typing import List

from src.data.models import Envoi
from src.data.repository_local import LocalRepository
from src.data.repository_supabase import SupabaseRepository
from src.sync.envois_sync import EnvoisSyncService


logger = logging.getLogger(__name__)








class SyncManager:


    """





    Orchestrates the synchronization of data between the local and remote repositories.





    """





    def __init__(self):





        self.local_repo = LocalRepository()





        self.remote_repo = SupabaseRepository()





        self.sync_service = EnvoisSyncService()





    def run_sync(self):


        """





        Performs a full two-way synchronization:





        1. Pushes local changes to the remote.





        2. Pulls remote changes to the local database.





        """





        logger.info("Starting synchronization...")





        try:





            self.push_local_changes()





            self.pull_remote_changes()





            logger.info("Synchronization completed successfully.")





        except Exception:





            logger.exception("An error occurred during synchronization")





    def push_local_changes(self):


        """





        Finds local items that are not on the remote or are newer, and pushes them.





        """





        logger.info("Pushing local changes to remote...")





        local_envois = self.local_repo.get_all_envois()





        remote_envois_list = self.remote_repo.get_all_envois()





        remote_envois = {envoi.id: envoi for envoi in remote_envois_list}





        to_upsert: List[Envoi] = []





        for local_envoi in local_envois:





            remote_envoi = remote_envois.get(local_envoi.id)





            if not remote_envoi or (


                local_envoi.updated_at


                and remote_envoi.updated_at


                and local_envoi.updated_at > remote_envoi.updated_at


            ):





                to_upsert.append(local_envoi)





        if to_upsert:





            logger.info(f"Found {len(to_upsert)} local envois to push.")





            self.sync_service.upsert_envois(to_upsert)





        else:





            logger.info("No local changes to push.")





    def pull_remote_changes(self):


        """





        Finds remote items that are not on the local db or are newer, and pulls them.





        """





        logger.info("Pulling remote changes to local...")





        remote_envois = self.remote_repo.get_all_envois()





        local_envois_list = self.local_repo.get_all_envois()





        local_envois = {envoi.id: envoi for envoi in local_envois_list}





        to_upsert_local: List[Envoi] = []





        for remote_envoi in remote_envois:





            local_envoi = local_envois.get(remote_envoi.id)





            if not local_envoi or (


                remote_envoi.updated_at


                and local_envoi.updated_at


                and remote_envoi.updated_at > local_envoi.updated_at


            ):





                to_upsert_local.append(remote_envoi)





        if to_upsert_local:





            logger.info(f"Found {len(to_upsert_local)} remote envois to pull.")





            for envoi in to_upsert_local:





                self.local_repo.create_or_update_envoi(envoi)





        else:





            logger.info("No remote changes to pull.")





    def get_sync_status(self):


        """





        Provides a summary of the differences between local and remote data.





        """





        try:





            local_envois = self.local_repo.get_all_envois()





            remote_envois = self.remote_repo.get_all_envois()





            local_ids = {e.id for e in local_envois}





            remote_ids = {e.id for e in remote_envois}





            only_local = local_ids - remote_ids





            only_remote = remote_ids - local_ids





            # Find items that exist in both but might have different versions





            common_ids = local_ids & remote_ids





            needs_push = []





            needs_pull = []





            local_map = {e.id: e for e in local_envois}





            remote_map = {e.id: e for e in remote_envois}





            for id in common_ids:





                local_e = local_map[id]





                remote_e = remote_map[id]





                if local_e.updated_at and remote_e.updated_at:





                    if local_e.updated_at > remote_e.updated_at:





                        needs_push.append(id)





                    elif remote_e.updated_at > local_e.updated_at:





                        needs_pull.append(id)





            return {


                "local_total": len(local_ids),


                "remote_total": len(remote_ids),


                "only_on_local": len(only_local),


                "only_on_remote": len(only_remote),


                "needs_push": len(needs_push) + len(only_local),


                "needs_pull": len(needs_pull) + len(only_remote),


            }





        except Exception as e:





            logger.exception("Could not get sync status.")





            return {"error": str(e)}


