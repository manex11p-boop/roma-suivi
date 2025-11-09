




import sys
from unittest.mock import patch

import pytest
from PyQt5.QtWidgets import QApplication, QDialog


# Add the root directory to the Python path





sys.path.insert(0, r"c:\Users\manex\OneDrive\Bureau\SUIVI\SUIVI_clean")








from gestion import MainWindow
from main import create_app


@pytest.fixture(scope="session")


def qapp():


    """Fixture to create a QApplication instance for the test session."""





    app = QApplication.instance()





    if app is None:





        app = QApplication(sys.argv)





    return app








def test_app_creation(qapp):


    """





    Test that the create_app factory successfully creates a MainWindow instance.





    This is a smoke test to ensure the application can boot to the main window





    after a successful login.





    """





    # Mock the LoginDialog to simulate a successful login





    with patch("main.LoginDialog") as MockLoginDialog:





        # Configure the mock dialog instance





        mock_instance = MockLoginDialog.return_value





        mock_instance.exec_.return_value = QDialog.Accepted





        mock_instance.user_level = 1  # Admin level





        mock_instance.username = "testadmin"





        # Mock the user manager





        with patch("main.UserManager") as MockUserManager:










            # Call the app factory





            app, main_window = create_app(datastore_type="sqlite")





            # --- Assertions ---





            # 1. Check that a MainWindow instance was created





            assert (


                main_window is not None


            ), "create_app should return a MainWindow instance."





            assert isinstance(


                main_window, MainWindow


            ), "The returned window should be an instance of MainWindow."





            # 2. Verify that the login dialog was shown





            mock_instance.exec_.assert_called_once()





            # 3. Verify that the user manager was instantiated





            MockUserManager.assert_called_once()





            # 4. Clean up the window to avoid it hanging





            main_window.close()


