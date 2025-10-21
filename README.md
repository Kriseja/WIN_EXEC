## WinExec

Application Windows avec interface moderne (type Streamlit) pour exécuter des plugins Python depuis une clé USB et traiter des fichiers XLS/XLSX.

### Fonctionnalités
- Import de fichiers XLS/XLSX
- Détection de clés USB et plugins (`plugin.json` + `plugin.py`)
- Exécution d'un plugin sur les fichiers sélectionnés
- Historique des exécutions

### Structure
```
app/
  main.py
  core/
    usb.py, plugins.py, xls.py, history.py
  ui/
    main_window.py
    views/
      home_view.py, upload_view.py, plugins_view.py, history_view.py
plugins/
  USB_SAMPLE/
    plugin.json
    plugin.py
```

### Développement (macOS/Windows)
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
python -m app.main
```

### Utiliser depuis n'importe quelle source Windows
- Placez `WinExec.exe` n'importe où (Disque local, Réseau, Clé USB). Double-cliquez.
- Les plugins peuvent être détectés depuis:
  - Un dossier `plugins` à côté de `WinExec.exe`
  - Le dossier `plugins` du répertoire courant
  - Les clés USB (scan manuel via le bouton)

### Build Windows (.exe)
Sur Windows PowerShell:
```powershell
./build_windows.ps1
```
Le binaire est dans `dist/WinExec.exe`.

Pour usage depuis une clé USB:
- Copiez `dist/WinExec.exe` à la racine de la clé USB.
- Vous pouvez aussi copier le dossier `plugins/` sur la clé pour y déposer vos plugins.
- Lancez `WinExec.exe` depuis la clé, uploadez vos fichiers XLS/XLSX et exécutez un plugin.

### Déployer ce projet sur GitHub
```bash
git init
git add .
git commit -m "Initial WinExec scaffold"
git branch -M main
git remote add origin https://github.com/Kriseja/WIN_EXEC.git
git push -u origin main
```

### Format plugin USB
Sur la clé USB (à n'importe quel niveau), un dossier contenant:
```
plugin.json
plugin.py
```
Exemple `plugin.json`:
```json
{
  "name": "Exemple Résumé XLS",
  "version": "0.1.0",
  "description": "Calcule le nombre total de lignes à travers les fichiers XLS/XLSX."
}
```
Exemple `plugin.py` (obligatoire: `run(inputs, params, output_dir)`):
```python
from pathlib import Path
from typing import List, Dict
import pandas as pd

def run(input_files: List[Path], params: Dict, output_dir: Path) -> str:
    # votre logique ici
    return "OK"
```

### Notes
- L'app détecte les volumes amovibles via WMIC (Windows) ou `/Volumes` (macOS)
- Les sorties des plugins sont placées dans `~/WinExec_Output`


