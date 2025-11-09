







def safe_int(x):





    if x is None or x == "":





        return None





    try:





        return int(str(x).replace(",", ".").split(".")[0])





    except Exception:





        return None








def safe_float(x):





    if x is None or x == "":





        return None





    try:





        return float(str(x).replace(",", "."))





    except Exception:





        return None


