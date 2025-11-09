# Configuration Interface Accueil

## Éléments d'Accueil

L'interface d'accueil de VS Code chat inclut :

- **Carré rouge de statut** : Bouton stop rouge pour interrompre les réponses
- **Trois rectangles d'identification** : Indicateurs des modes Agent/MCP/etc.
- **Message d'ouverture** : Message d'accueil "Aropas…" affiché au début des conversations

## Configuration VS Code

Les settings suivants doivent être activés dans `settings.json` :

```json
{
    "chat.experimental.showIterationControls": true,
    "chat.experimental.defaultMode": "agent",
    "github.copilot.chat.welcomeMessage": true,
    "workbench.panel.defaultLocation": "right"
}
```

## Restauration

Si les éléments disparaissent :

1. Vérifier que les settings ci-dessus sont présents
2. Redémarrer VS Code
3. Ouvrir le panel chat à droite

## Historique

- Sauvegarde créée : backup_ui_chat_20251107_164354.zip
- Settings configurés le 2025-11-07
