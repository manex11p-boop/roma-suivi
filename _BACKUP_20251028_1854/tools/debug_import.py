import os


print("CWD=", os.getcwd())

print("main_app.py exists:", os.path.exists("main_app.py"))

try:

    import main_app

    print("Imported main_app OK:", main_app.__name__)

except Exception as e:

    print("Import main_app failed:", type(e).__name__, e)
