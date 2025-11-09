







def update_user(self, username, new_password=None, new_niveau=None):





    if not self.sb:





        return False, "Supabase non initialisà©"





    username = (username or "").strip()





    if not username:





        return False, "Identifiant manquant"





    updates = {}





    if new_password not in (None, ""):





        hashed = hashlib.sha256(new_password.encode("utf-8")).hexdigest()





        updates[USERS_FIELDS["password"][0]] = hashed





    if new_niveau is not None:





        try:





            updates[USERS_FIELDS["niveau"][0]] = int(new_niveau)





        except Exception:





            pass





    if not updates:





        return True, None  # rien à  changer





    try:





        self.sb.table(T_USERS).update(updates).eq(


            USERS_FIELDS["username"][0], username


        ).execute()





        return True, None





    except Exception as e:





        return False, str(e)








def delete_user(self, username):





    if not self.sb:





        return False, "Supabase non initialisà©"





    username = (username or "").strip()





    if not username:





        return False, "Identifiant manquant"





    try:





        self.sb.table(T_USERS).delete().eq(


            USERS_FIELDS["username"][0], username


        ).execute()





        return True, None





    except Exception as e:





        return False, str(e)


