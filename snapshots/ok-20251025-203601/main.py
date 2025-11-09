import pathlib
import sys

from PyQt5.QtWidgets import QApplication, QDialog

from gestion import LoginDialog, MainWindow, UserManager


# --- Configure sys.path ---





# Ensure the application's root and source directories are in the path





ROOT = pathlib.Path(__file__).resolve().parent





SRC = ROOT / "src"





for p in (ROOT, SRC):





    if p.exists() and str(p) not in sys.path:





        sys.path.insert(0, str(p))








# --- Application Imports ---





# These are now at the top level after path configuration








def create_app(datastore_type: str = None):


    """Application factory."""





    app = QApplication(sys.argv)





    # Initialize the user manager, which handles authentication.





    user_manager = UserManager()





    # Show the login dialog.





    login_dialog = LoginDialog(user_manager)





    if login_dialog.exec_() != QDialog.Accepted:





        return None, None





    # On successful login, create and show the main window.





    main_window = MainWindow(


        user_manager=user_manager,


        level=login_dialog.user_level,


        username=login_dialog.username,


        datastore_type=datastore_type,


    )





    return app, main_window








def main():


    """Main entry point for the application."""





    # The datastore type is now determined by get_datastore_type() by default





    # but can be overridden for testing or specific configurations.





    app, main_window = create_app()





    if main_window:





        main_window.show()





        sys.exit(app.exec_())








if __name__ == "__main__":





    main()


