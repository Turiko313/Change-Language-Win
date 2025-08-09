# Windows Settings Changer

A powerful Python application to quickly configure and customize a wide range of settings on Windows 11. This tool is designed to streamline the setup of a new Windows installation by providing a single interface for common changes.

The application is distributed as a standalone `.exe` file created with PyInstaller, so **no Python installation is required** on the target machine.

---

## Features

- **Language Management:**
  - Change the Windows Display Language.
  - View all available language packs for your version of Windows.
  - Install new language packs directly from the application.
  - Option to install or exclude optional language features (like Speech and Handwriting).
- **Keyboard Layouts:**
  - View and set the default keyboard layout for any installed language.
- **Regional Settings:**
  - Change the system's Time Zone.
  - Change the system's Region (System Locale).
  - Change the user's Regional Format (Culture).
- **Appearance:**
  - Switch between Windows Light and Dark themes for both apps and the system.
- **Format Customization:**
  - Customize the short date format (e.g., `yyyy-MM-dd`, `dd/MM/yyyy`).
  - Customize the short time format (12-hour vs. 24-hour).
  - Set the first day of the week (Sunday, Monday, etc.).
- **Advanced:**
  - Option to copy all selected settings to the Welcome Screen, System Accounts, and/or New User Accounts.

## How to Use

The process is in two simple steps: Build and Run.

### Step 1: Build the Application

1.  Make sure you have Python installed on your development machine to run the build script.
2.  Download all the files from this repository (`win_settings_changer.py`, `build.bat`, etc.).
3.  Double-click the **`build.bat`** script.
4.  This script will automatically install the necessary Python libraries and compile the application.
5.  When it's finished, it will move the final executable, **`Windows Settings Changer.exe`**, to the current folder and delete all temporary build files.

### Step 2: Run the Application

1.  Simply double-click the generated **`Windows Settings Changer.exe`** file.
2.  The application will automatically request the administrator privileges it needs to run.
3.  Use the interface to select your desired settings and click "Apply Settings". A restart is required for some changes to take full effect.

---
---

# Changeur de Paramètres Windows

Une puissante application Python pour configurer et personnaliser rapidement un large éventail de paramètres sur Windows 11. Cet outil est conçu pour rationaliser la configuration d'une nouvelle installation de Windows en fournissant une interface unique pour les modifications courantes.

L'application est distribuée sous la forme d'un fichier `.exe` autonome créé avec PyInstaller, donc **aucune installation de Python n'est requise** sur la machine cible.

---

## Fonctionnalités

- **Gestion de la Langue :**
  - Changer la langue d'affichage de Windows.
  - Afficher tous les packs de langue disponibles pour votre version de Windows.
  - Installer de nouveaux packs de langue directement depuis l'application.
  - Option pour inclure ou exclure les composants linguistiques optionnels (comme la reconnaissance vocale et l'écriture manuscrite).
- **Dispositions de Clavier :**
  - Afficher et définir la disposition de clavier par défaut pour n'importe quelle langue installée.
- **Paramètres Régionaux :**
  - Changer le fuseau horaire du système.
  - Changer la région du système (Paramètres régionaux système).
  - Changer le format régional de l'utilisateur (Culture).
- **Apparence :**
  - Basculer entre les thèmes Clair et Sombre de Windows pour les applications et le système.
- **Personnalisation des Formats :**
  - Personnaliser le format de date courte (ex: `yyyy-MM-dd`, `dd/MM/yyyy`).
  - Personnaliser le format d'heure courte (12 heures vs 24 heures).
  - Définir le premier jour de la semaine (dimanche, lundi, etc.).
- **Avancé :**
  - Option pour copier tous les paramètres sélectionnés vers l'écran d'accueil, les comptes système et/ou les nouveaux comptes utilisateurs.

## Comment Utiliser

Le processus se déroule en deux étapes simples : Compiler et Lancer.

### Étape 1 : Compiler l'Application

1.  Assurez-vous d'avoir Python installé sur votre machine de développement pour pouvoir exécuter le script de compilation.
2.  Téléchargez tous les fichiers de ce dépôt (`win_settings_changer.py`, `build.bat`, etc.).
3.  Double-cliquez sur le script **`build.bat`**.
4.  Ce script installera automatiquement les bibliothèques Python nécessaires et compilera l'application.
5.  Une fois terminé, il déplacera l'exécutable final, **`Windows Settings Changer.exe`**, dans le dossier actuel et supprimera tous les fichiers de compilation temporaires.

### Étape 2 : Lancer l'Application

1.  Double-cliquez simplement sur le fichier **`Windows Settings Changer.exe`** qui a été généré.
2.  L'application demandera automatiquement les privilèges d'administrateur dont elle a besoin pour fonctionner.
3.  Utilisez l'interface pour sélectionner les paramètres souhaités et cliquez sur "Apply Settings". Un redémarrage est nécessaire pour que certaines modifications prennent pleinement effet.
