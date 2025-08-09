# Windows Settings Changer

A powerful Python application to quickly configure and customize a wide range of settings on Windows 11. This tool streamlines the setup of a new Windows installation by providing a single interface for common changes, and is distributed as a standalone `.exe` file that requires no Python installation.

![Application Screenshot](screenshot.gif)

---

## Features

*   **Language & Keyboards**:
    *   Change the Windows Display Language by selecting from a list of all available language packs.
    *   Install new language packs, including optional features (Speech, Handwriting, etc.), directly from the app.
    *   Set the default keyboard layout for any installed language.
*   **Region & Time**:
    *   Change the system's Time Zone, Region (System Locale), and Regional Format (Culture).
    *   Customize specific date and time formats (short/long, 12/24-hour) and set the first day of the week.
*   **System & Appearance**:
    *   Switch between Windows Light and Dark themes.
    *   Copy all settings to the Welcome Screen, System Accounts, and New User Accounts.
    *   Optionally shut down the PC automatically after all settings are applied.

---

## How to Use

The process is two simple steps: **Build** and **Run**.

### 1. Build the Application

*   Make sure you have Python installed on your development machine to run the build script.
*   Download all the files from this repository.
*   Double-click the **`build.bat`** script.
*   This will automatically install the necessary dependencies, compile the application, and place the final **`Windows Settings Changer.exe`** in the current folder.

### 2. Run the Application

*   Simply double-click the generated **`Windows Settings Changer.exe`** file.
*   The application will automatically request the administrator privileges it needs.
*   Use the interface to select your desired settings and click "Apply Settings".
*   A progress bar will show activity during long operations. A restart is required for some changes to take full effect.
