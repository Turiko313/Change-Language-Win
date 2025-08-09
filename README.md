# Windows Settings Changer

A Python application to quickly change language, time zone, and regional settings on Windows 11.

## Features

- Change Display Language
- Change Time Zone
- Change Region (System Locale)
- Change Regional Format (Culture)
- Apply settings to Welcome Screen and New User accounts
- Automatic installation of required libraries.

## Requirements

- Windows 11
- Python 3.x
- Administrator privileges to run the script.

## How to Run

### Automatic Method (Recommended)

1.  Download the `win_settings_changer.py` script.
2.  Right-click on the file and select **"Run as administrator"**.
3.  If the required `ttkbootstrap` library is not installed, the script will ask for your permission to install it. Click "Yes".
4.  The script will then install the library and restart itself. The main application window will appear.

### Manual Installation

If the automatic installation fails, you can follow these steps:

1.  **Install Python:** If you don't have it, download and install Python from [python.org](https://www.python.org/downloads/). Make sure to check **"Add Python to PATH"** during installation.
2.  **Open a Command Prompt as Administrator:**
    *   Click the Start menu.
    *   Type `cmd`.
    *   Right-click on "Command Prompt" and select **"Run as administrator"**.
3.  **Install the required library:** In the administrator command prompt, type the following command and press Enter:
    ```
    pip install ttkbootstrap
    ```
4.  **Run the script:** In the same administrator command prompt, navigate to the directory where you saved `win_settings_changer.py` and run it using:
    ```
    python win_settings_changer.py
    ```

---

# Changeur de Paramètres Windows

Une application Python pour changer rapidement la langue, le fuseau horaire et les paramètres régionaux sur Windows 11.

## Fonctionnalités

- Changer la langue d'affichage
- Changer le fuseau horaire
- Changer la région (Paramètres régionaux du système)
- Changer le format régional (Culture)
- Appliquer les paramètres à l'écran d'accueil et aux nouveaux comptes utilisateurs
- Installation automatique des bibliothèques requises.

## Prérequis

- Windows 11
- Python 3.x
- Droits d'administrateur pour exécuter le script.

## Comment l'exécuter

### Méthode Automatique (Recommandée)

1.  Téléchargez le script `win_settings_changer.py`.
2.  Faites un clic droit sur le fichier et sélectionnez **"Exécuter en tant qu'administrateur"**.
3.  Si la bibliothèque requise `ttkbootstrap` n'est pas installée, le script vous demandera la permission de l'installer. Cliquez sur "Oui".
4.  Le script installera alors la bibliothèque et redémarrera. La fenêtre principale de l'application apparaîtra.

### Installation Manuelle

Si l'installation automatique échoue, vous pouvez suivre ces étapes :

1.  **Installer Python :** Si vous ne l'avez pas, téléchargez et installez Python depuis [python.org](https://www.python.org/downloads/). Assurez-vous de cocher la case **"Add Python to PATH"** lors de l'installation.
2.  **Ouvrir une Invite de Commandes en tant qu'administrateur :**
    *   Cliquez sur le menu Démarrer.
    *   Tapez `cmd`.
    *   Faites un clic droit sur "Invite de commandes" et sélectionnez **"Exécuter en tant qu'administrateur"**.
3.  **Installer la bibliothèque requise :** Dans l'invite de commandes administrateur, tapez la commande suivante et appuyez sur Entrée :
    ```
    pip install ttkbootstrap
    ```
4.  **Exécuter le script :** Dans la même invite de commandes, naviguez jusqu'au répertoire où vous avez sauvegardé `win_settings_changer.py` et exécutez-le avec :
    ```
    python win_settings_changer.py
    ```
