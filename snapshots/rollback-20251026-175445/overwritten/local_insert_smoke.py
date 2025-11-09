




import sqlite3
import time

from src.utils.normalize import safe_float, safe_int


con = sqlite3.connect("db/roma.db")





cur = con.cursor()








ref = f"TEST-{int(time.time())}"





row = {


    "type": "Pià¨ces",


    "description": "test svcode",


    "reference": ref,


    "qte_prevue": safe_int("50"),


    "qte_recue": safe_int("40"),


    "poids": safe_float("12.5"),


    "cout": safe_float("5.0"),


}








columns = ",".join(row.keys())





placeholders = ",".join("?" for _ in row)





cur.execute(


    f"INSERT INTO envois ({columns}) VALUES ({placeholders})", tuple(row.values())


)





con.commit()





con.close()





print("œ… Insert local envois OK †’", ref)


