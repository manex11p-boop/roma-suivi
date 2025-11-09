




"""





Script pour configurer les credentials Supabase interactivement.





"""








import os
import sys
from pathlib import Path


ROOT = Path(__file__).parent.parent





ENV_FILE = ROOT / ".env"





ENV_EXAMPLE = ROOT / ".env.example"








print("=" * 80)





print("CONFIGURATION SUPABASE - Assistant de configuration")





print("=" * 80)





print()








# Check if .env already exists





if ENV_FILE.exists():





    print(f"œ“ Fichier .env trouvà©: {ENV_FILE}")





    print()





    # Read existing values





    env_content = ENV_FILE.read_text(encoding="utf-8")





    has_url = (


        "SUPABASE_URL=" in env_content


        and not env_content.split("SUPABASE_URL=")[1].split("\n")[0].strip() == ""


    )





    has_key = (


        "SUPABASE_ANON_KEY=" in env_content


        and not env_content.split("SUPABASE_ANON_KEY=")[1].split("\n")[0].strip() == ""


    )





    if has_url and has_key:





        print("œ“ Les credentials Supabase sont dà©jà  configurà©s dans .env")





        print()





        print("Valeurs actuelles:")





        for line in env_content.split("\n"):





            if line.startswith("SUPABASE_URL="):





                url = line.split("=", 1)[1].strip()





                print(f"  SUPABASE_URL = {url[:50]}...")





            elif line.startswith("SUPABASE_ANON_KEY="):





                key = line.split("=", 1)[1].strip()





                print(f"  SUPABASE_ANON_KEY = {key[:20] if key else '(vide)'}...")





        print()





        print("Pour changer les credentials, à©ditez directement le fichier .env")





        print(f"Chemin: {ENV_FILE}")





        sys.exit(0)





    else:





        print(


            "š ï¸  Le fichier .env existe mais les credentials Supabase sont incomplets"


        )





        print()





else:





    print("„¹ï¸  Fichier .env non trouvà©")





    print()








# Instructions





print("=" * 80)





print("INSTRUCTIONS")





print("=" * 80)





print()





print("Pour configurer Supabase, vous avez besoin de:")





print()





print("1. SUPABASE_URL")





print("   †’ Dans votre projet Supabase: Settings †’ API †’ Project URL")





print("   †’ Format: https://xxxxxxxxxxxxx.supabase.co")





print()





print("2. SUPABASE_ANON_KEY")





print(


    "   †’ Dans votre projet Supabase: Settings †’ API †’ Project API keys †’ anon public"


)





print("   †’ Format: eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...")





print()





print("=" * 80)





print()








# Ask user





response = input("Voulez-vous configurer maintenant? (o/n): ").strip().lower()








if response not in ["o", "oui", "y", "yes"]:





    print("\n Configuration annulà©e.")





    print(f"\nðŸ’¡ Vous pouvez configurer manuellement en crà©ant {ENV_FILE}")





    print(f"   Utilisez {ENV_EXAMPLE} comme modà¨le.")





    sys.exit(0)








print()





print("=" * 80)





print("SAISIE DES CREDENTIALS")





print("=" * 80)





print()








# Get URL





url = input("SUPABASE_URL (https://...): ").strip()





if not url:





    print("Œ URL requise. Configuration annulà©e.")





    sys.exit(1)








if not url.startswith("https://"):





    print("š ï¸  L'URL devrait commencer par https://")





    confirm = input("Continuer quand même? (o/n): ").strip().lower()





    if confirm not in ["o", "oui", "y", "yes"]:





        sys.exit(1)








# Get ANON key





key = input("SUPABASE_ANON_KEY (eyJ...): ").strip()





if not key:





    print("Œ ANON_KEY requise. Configuration annulà©e.")





    sys.exit(1)








# Create or update .env





print()





print("Crà©ation/mise à  jour du fichier .env...")








if ENV_FILE.exists():





    # Update existing





    lines = ENV_FILE.read_text(encoding="utf-8").split("\n")





    new_lines = []





    url_set = False





    key_set = False





    for line in lines:





        if line.startswith("SUPABASE_URL="):





            new_lines.append(f"SUPABASE_URL={url}")





            url_set = True





        elif line.startswith("SUPABASE_ANON_KEY="):





            new_lines.append(f"SUPABASE_ANON_KEY={key}")





            key_set = True





        else:





            new_lines.append(line)





    # Add if not found





    if not url_set:





        new_lines.insert(0, f"SUPABASE_URL={url}")





    if not key_set:





        new_lines.insert(1, f"SUPABASE_ANON_KEY={key}")





    ENV_FILE.write_text("\n".join(new_lines), encoding="utf-8")





else:





    # Create from example or scratch





    if ENV_EXAMPLE.exists():





        content = ENV_EXAMPLE.read_text(encoding="utf-8")





        content = content.replace("SUPABASE_URL=", f"SUPABASE_URL={url}")





        content = content.replace("SUPABASE_ANON_KEY=", f"SUPABASE_ANON_KEY={key}")





    else:





        content = f"""# Supabase credentials





SUPABASE_URL={url}





SUPABASE_ANON_KEY={key}











# Datastore mode





ROMA_DATASTORE=supabase











# Other settings





ENV=dev





APP_DEBUG=0





"""





    ENV_FILE.write_text(content, encoding="utf-8")








print(f"œ“ Fichier .env crà©à©/mis à  jour: {ENV_FILE}")





print()








# Test connection





print("=" * 80)





print("TEST DE CONNEXION")





print("=" * 80)





print()








try:





    # Set env vars for this process





    os.environ["SUPABASE_URL"] = url





    os.environ["SUPABASE_ANON_KEY"] = key





    from supabase import create_client





    client = create_client(url, key)





    # Try a simple query





    result = client.table("envois").select("id").limit(1).execute()





    print("œ“ Connexion rà©ussie!")





    print(


        f"œ“ Table 'envois' accessible ({len(result.data or [])} lignes dans le sample)"


    )





    print()





    print("=" * 80)





    print("œ… CONFIGURATION TERMINà‰E AVEC SUCCàˆS")





    print("=" * 80)





    print()





    print("Prochaines à©tapes:")





    print("  1. Exà©cuter les migrations SQL dans Supabase (voir docs/)")





    print("  2. Tester avec: python scripts/diag_supabase.py")





    print("  3. Lancer l'application: python main.app.py")








except Exception as e:





    print(f"Œ Erreur de connexion: {e}")





    print()





    print("Và©rifiez:")





    print("  - L'URL est correcte")





    print("  - La clà© ANON_KEY est valide")





    print("  - Votre projet Supabase est actif")





    print("  - La table 'envois' existe")





    print()





    print("Les credentials ont à©tà© sauvegardà©s dans .env")





    print("Vous pouvez rà©essayer plus tard avec: python scripts/diag_supabase.py")





    sys.exit(1)


