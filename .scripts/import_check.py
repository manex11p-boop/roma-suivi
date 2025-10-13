import importlib
mods = ['PyQt5','dotenv','supabase','reportlab','xlsxwriter','matplotlib','numpy']
for m in mods:
    try:
        mod = importlib.import_module(m)
        v = getattr(mod, '__version__', getattr(mod, 'VERSION', 'unknown'))
        print(m, 'OK', v)
    except Exception as e:
        print(m, 'FAILED', e)
