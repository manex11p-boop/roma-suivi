




"""Central RBAC helper.











Provides `apply_permissions(win, user_level)` implementing the exact RBAC matrix





required by the user. The implementation is minimal and defensive: missing





widgets are ignored so the helper can be used across duplicated UIs.











Roles (numbers):





 - 1 = admin





 - 2 = direction





 - 3 = cadre





 - 4 = operateur (default)











Important Cadre rule (verbatim from the requirement):





 "pour utilisateur cadre ajoute quil peut creer et modifier des utilisateurs mais





 seulement niveau 4 operateur , et il a pas acces a loglet tableau de bord ni





 statistiques mais ne change pas le reste"











This helper implements that exactly: cadre can create/update users but the





user-level widget (`u_lvl`) is restricted to a single choice '4 - Opà©rateurs'





and disabled. Cadre does not see dashboard/statistics tabs (hidden).





"""








from typing import Any


def _get(win: Any, name: str, default=None):


    """Return attribute `name` from `win` or `default` if missing/errored."""





    try:





        return getattr(win, name, default)





    except Exception:





        return default








def apply_permissions(win: Any, user_level: Any) -> None:


    """Apply RBAC UI permissions to the given window instance.











    The helper is defensive: it uses getattr and ignores missing widgets so it





    can be called on different windows with varying widget sets.





    """





    # normalize level -> int, default to 4 (operateur) on any problem





    try:





        lvl = int(user_level or 0)





    except Exception:





        lvl = 4





    if lvl not in (1, 2, 3, 4):





        lvl = 4





    tabs = _get(win, "tabs")





    def _show_tab(i: int):





        if tabs is None:





            return





        try:





            if hasattr(tabs, "setTabVisible"):





                tabs.setTabVisible(i, True)





            else:





                tabs.setTabEnabled(i, True)





        except Exception:





            pass





    def _hide_tab(i: int):





        if tabs is None:





            return





        try:





            if hasattr(tabs, "setTabVisible"):





                tabs.setTabVisible(i, False)





            else:





                tabs.setTabEnabled(i, False)





        except Exception:





            pass





    def _enable(name: str, val: bool):





        w = _get(win, name)





        if w is None:





            return





        try:





            w.setEnabled(bool(val))





        except Exception:





            # some widgets expose setReadOnly instead





            try:





                if hasattr(w, "setReadOnly"):





                    w.setReadOnly(not bool(val))





            except Exception:





                pass





    def _hide(name: str):





        w = _get(win, name)





        if w is None:





            return





        try:





            w.hide()





        except Exception:





            try:





                w.setVisible(False)





            except Exception:





                pass





    def _show(name: str):





        w = _get(win, name)





        if w is None:





            return





        try:





            w.show()





            w.setEnabled(True)





        except Exception:





            try:





                w.setEnabled(True)





            except Exception:





                pass





    # sensible defaults: make tabs and common buttons visible/enabled





    if tabs is not None:





        try:





            for i in range(tabs.count()):





                _show_tab(i)





        except Exception:





            pass





    for b in (


        "bt_save",


        "btn_rec",


        "btn_del",


        "btn_csv",


        "btn_pdf",


        "btn_late",


        "btn_export_excel",


    ):





        _show(b)





    for b in ("btn_create", "btn_update", "btn_delete"):





        _show(b)





    # create form editable by default





    try:





        fields = (


            "in_id",


            "in_type",


            "in_desc",


            "in_qprev",


            "in_exped",


            "in_dest",


            "in_addr",


            "in_prevdate",


            "in_delay",


            "in_poids",


            "in_transp",


            "in_mode",


            "in_cout",


        )





        for f in fields:





            w = _get(win, f)





            if w is None:





                continue





            try:





                if hasattr(w, "setReadOnly"):





                    w.setReadOnly(False)





                else:





                    w.setEnabled(True)





            except Exception:





                try:





                    w.setEnabled(True)





                except Exception:





                    pass





    except Exception:





        pass





    # ADMIN: full access





    if lvl == 1:





        _enable("btn_del", True)





        return





    # DIRECTION





    if lvl == 2:





        # show only tabs 0,2,3,4 (exact as requested)





        if tabs is not None:





            try:





                for i in range(tabs.count()):





                    if i in (0, 2, 3, 4):





                        _show_tab(i)





                    else:





                        _hide_tab(i)





            except Exception:





                pass





        _enable("bt_save", False)





        _enable("btn_rec", False)





        _hide("btn_del")





        _enable("btn_csv", True)





        _enable("btn_pdf", True)





        _enable("btn_late", True)





        _enable("btn_export_excel", True)





        _enable("btn_create", False)





        _enable("btn_update", False)





        _enable("btn_delete", False)





        _enable("u_name", False)





        _enable("u_pwd", False)





        _enable("u_lvl", False)





        # make form read-only for direction





        try:





            for f in fields:





                w = _get(win, f)





                if w is None:





                    continue





                try:





                    if hasattr(w, "setReadOnly"):





                        w.setReadOnly(True)





                    else:





                        w.setEnabled(False)





                except Exception:





                    try:





                        w.setEnabled(False)





                    except Exception:





                        pass





        except Exception:





            pass





        return





    # CADRE





    if lvl == 3:





        # hide dashboard/statistics (exact requirement: pas acces a ... tableau de bord ni statistiques)





        if tabs is not None:





            try:





                for i in range(tabs.count()):





                    if i in (1, 2, 4):





                        _show_tab(i)





                    else:





                        _hide_tab(i)





            except Exception:





                pass





        _enable("bt_save", True)





        _enable("btn_rec", True)





        _hide("btn_del")





        _enable("btn_csv", True)





        _enable("btn_late", True)





        _enable("btn_pdf", False)





        # Cadre may create and modify users BUT only as level 4 (operators).





        # Enforce UI: restrict u_lvl choices to a single '4 - Opà©rateurs' and disable the widget.





        u_lvl = _get(win, "u_lvl")





        if u_lvl is not None:





            try:





                if hasattr(u_lvl, "clear") and hasattr(u_lvl, "addItems"):





                    u_lvl.clear()





                    u_lvl.addItems(["4 - Opà©rateurs"])





                    try:





                        u_lvl.setCurrentIndex(0)





                    except Exception:





                        pass





                else:





                    try:





                        # combobox-like alternatives





                        u_lvl.setCurrentText("4 - Opà©rateurs")





                    except Exception:





                        pass





                u_lvl.setEnabled(False)





            except Exception:





                try:





                    u_lvl.setEnabled(False)





                except Exception:





                    pass





        _enable("btn_create", True)





        _enable("btn_update", True)





        _enable("btn_delete", False)





        _enable("u_name", True)





        _enable("u_pwd", True)





        return





    # OPERATEUR (default)





    if tabs is not None:





        try:





            for i in range(tabs.count()):





                if i in (0, 1, 2):





                    _show_tab(i)





                else:





                    _hide_tab(i)





        except Exception:





            pass





    _enable("btn_rec", True)





    _hide("btn_del")





    _enable("btn_csv", False)





    _enable("btn_pdf", False)





    _enable("btn_late", False)


