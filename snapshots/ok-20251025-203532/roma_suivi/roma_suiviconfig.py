




from __future__ import annotations


"""Gestion de la configuration et des paramà¨tres applicatifs."""








import os
from dataclasses import dataclass, field
from pathlib import Path


try:





    import yaml





except ModuleNotFoundError:  # pragma: no cover - fallback minimaliste





    yaml = None  # type: ignore








try:





    from dotenv import load_dotenv





except ModuleNotFoundError:  # pragma: no cover - fallback





    def load_dotenv(*args, **kwargs):





        return False








APP_NAME = "ROMA Suivi"





DEFAULT_CONFIG_PATH = Path("config/config.yaml")





ENV_FILE = Path(".env")








@dataclass


class ImpressionModele:


    """Dà©crit un gabarit d'impression disponible."""





    nom: str





    format_page: str





    description: str





    actif: bool = True








@dataclass


class RomaConfig:


    """Structure regroupant les paramà¨tres fonctionnels."""





    couleurs_statuts: dict[str, str] = field(


        default_factory=lambda: {


            "Nouveau": "#F97316",


            "En attente": "#F97316",


            "Action requise": "#DC2626",


            "Conforme": "#059669",


            "Annulà©": "#4B5563",


        }


    )





    seuil_retard_jours: int = 2





    prefixe_envoi: str = "ROMA"





    pays_defaut: str = "CD"





    devise_defaut: str = "USD"





    masquage_cout_transport: bool = False





    gabarits_impression: dict[str, ImpressionModele] = field(default_factory=dict)








@dataclass


class Settings:


    """Paramà¨tres globaux de l'application."""





    datastore: str = "sqlite"





    supabase_url: str = ""





    supabase_anon_key: str = ""





    supabase_service_role: str = ""





    base_dir: Path = Path.cwd()





    config: RomaConfig = field(default_factory=RomaConfig)





    @property


    def data_dir(self) -> Path:


        """Rà©pertoire des donnà©es locales (db, imports, exports)."""





        data_path = self.base_dir / "data"





        data_path.mkdir(parents=True, exist_ok=True)





        return data_path








def load_settings(config_path: Path | None = None) -> Settings:


    """Charge les variables d'environnement et la configuration YAML."""





    load_dotenv(ENV_FILE)  # ne plante pas si absent





    datastore = os.getenv("ROMA_DATASTORE", "sqlite").lower()





    supabase_url = os.getenv("SUPABASE_URL", "").strip()





    supabase_anon_key = os.getenv("SUPABASE_ANON_KEY", "").strip()





    supabase_service_role = os.getenv("SUPABASE_SERVICE_ROLE", "").strip()





    cfg_path = config_path or DEFAULT_CONFIG_PATH





    config = RomaConfig()





    if cfg_path.exists() and yaml:





        with cfg_path.open("r", encoding="utf-8") as fh:





            raw = yaml.safe_load(fh) or {}





        couleurs = raw.get("couleurs_statuts", {})





        if couleurs:





            config.couleurs_statuts.update(


                {str(k): str(v) for k, v in couleurs.items()}


            )





        config.seuil_retard_jours = int(


            raw.get("seuil_retard_jours", config.seuil_retard_jours)


        )





        config.prefixe_envoi = str(raw.get("prefixe_envoi", config.prefixe_envoi))





        config.pays_defaut = str(raw.get("pays_defaut", config.pays_defaut))





        config.devise_defaut = str(raw.get("devise_defaut", config.devise_defaut))





        config.masquage_cout_transport = bool(


            raw.get("masquage_cout_transport", config.masquage_cout_transport)


        )





        gabarits = raw.get("gabarits_impression", {})





        config.gabarits_impression = {


            key: ImpressionModele(


                nom=key,


                format_page=str(value.get("format_page", "A4")),


                description=str(value.get("description", "")),


                actif=bool(value.get("actif", True)),


            )


            for key, value in gabarits.items()


        }





    return Settings(


        datastore=datastore,


        supabase_url=supabase_url,


        supabase_anon_key=supabase_anon_key,


        supabase_service_role=supabase_service_role,


        base_dir=Path.cwd(),


        config=config,


    )


