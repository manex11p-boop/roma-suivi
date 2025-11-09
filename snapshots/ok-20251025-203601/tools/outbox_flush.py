




try:





    from dotenv import load_dotenv





    # Ensure .env is loaded for scripts and overrides parent env





    load_dotenv(override=True)





except Exception:





    pass








import time

from src.outbox_sync import process_once


total = 0





for _ in range(60):





    n = process_once()





    total += n





    if n == 0:





        time.sleep(1.5)





    else:





        print("sent", n)





print("Flush done:", total)


