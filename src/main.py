import os
import sys


# Ajoute la racine du projet au sys.path pour permettre l'import de main_app


project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


if project_root not in sys.path:

    sys.path.insert(0, project_root)


# Importe le module principal de l'application


# Il est attendu que ce fichier soit à la racine du projet


try:

    import main_app


except ImportError:

    print("ERREUR: Impossible de trouver main_app.py à la racine du projet.")

    print("Vérifiez que le fichier existe et que le chemin est correct.")

    sys.exit(1)


def main():
    """Point d'entrée principal qui gère l'authentification et lance l'application."""

    # Créer l'application Qt en premier

    app = main_app.QApplication(sys.argv)

    # Créer l'instance FirebaseManager

    fb = main_app.FirebaseManager()

    # Afficher la boîte de dialogue de connexion

    login_dialog = main_app.LoginDialog(fb)

    if login_dialog.exec_() != login_dialog.Accepted:

        # L'utilisateur a annulé la connexion

        return

    # Récupérer les informations de l'utilisateur connecté

    user_level = login_dialog.user_level

    username = login_dialog.username

    # Créer et afficher la fenêtre principale

    window = main_app.MainWindow(fb, user_level, username)

    window.show()

    # Lancer la boucle d'événements

    sys.exit(app.exec_())


if __name__ == "__main__":

    main()
