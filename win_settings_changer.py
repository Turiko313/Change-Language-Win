import tkinter as tk
from tkinter import ttk, messagebox
import ttkbootstrap as tb
import subprocess
import ctypes
import sys
import os

class WinSettingsChanger(tb.Window):
    def __init__(self):
        super().__init__(themename="flatly")
        self.title("Windows Settings Changer")
        self.geometry("600x500")
        self.resizable(False, False)

        # This will hold the data for our dropdowns
        self.languages = []
        self.timezones = []
        self.regions = self.get_common_cultures()
        self.formats = self.get_common_cultures()

        self.create_widgets()
        self.populate_dropdowns()

    def create_widgets(self):
        main_frame = tb.Frame(self, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # --- Row 0: Language ---
        tb.Label(main_frame, text="Display Language:", font=("Helvetica", 10, "bold")).grid(row=0, column=0, sticky="w", pady=5)
        self.lang_combo = tb.Combobox(main_frame, state="readonly", width=40)
        self.lang_combo.grid(row=0, column=1, sticky="ew", padx=10)

        # --- Row 1: Time Zone ---
        tb.Label(main_frame, text="Time Zone:", font=("Helvetica", 10, "bold")).grid(row=1, column=0, sticky="w", pady=5)
        self.tz_combo = tb.Combobox(main_frame, state="readonly", width=40)
        self.tz_combo.grid(row=1, column=1, sticky="ew", padx=10)

        # --- Row 2: Region ---
        tb.Label(main_frame, text="Region (System Locale):", font=("Helvetica", 10, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.region_combo = tb.Combobox(main_frame, state="readonly", width=40)
        self.region_combo.grid(row=2, column=1, sticky="ew", padx=10)

        # --- Row 3: Regional Format ---
        tb.Label(main_frame, text="Regional Format (Culture):", font=("Helvetica", 10, "bold")).grid(row=3, column=0, sticky="w", pady=5)
        self.format_combo = tb.Combobox(main_frame, state="readonly", width=40)
        self.format_combo.grid(row=3, column=1, sticky="ew", padx=10)

        # --- Advanced Options ---
        adv_frame = tb.Labelframe(main_frame, text="Advanced Copy Options", padding=15)
        adv_frame.grid(row=4, column=0, columnspan=2, pady=20, sticky="ew")

        self.copy_welcome = tk.BooleanVar()
        self.copy_new_user = tk.BooleanVar()

        tb.Checkbutton(adv_frame, text="Copy settings to Welcome screen and system accounts", variable=self.copy_welcome).pack(anchor="w")
        tb.Checkbutton(adv_frame, text="Copy settings to new user accounts", variable=self.copy_new_user).pack(anchor="w")

        # --- Apply Button ---
        self.apply_button = tb.Button(main_frame, text="Apply Settings", command=self.apply_settings, bootstyle="primary")
        self.apply_button.grid(row=5, column=0, columnspan=2, pady=10)

        # --- Status Area ---
        self.status_label = tb.Label(main_frame, text="Ready. Requires Administrator rights.", wraplength=550, justify=tk.LEFT)
        self.status_label.grid(row=6, column=0, columnspan=2, pady=10, sticky="w")

    def run_powershell(self, command):
        """Executes a PowerShell command and returns the output."""
        try:
            # Use shell=True for simplicity, but be cautious with user-provided input
            # In this case, we construct all commands, so it's safer.
            # Using 'powershell.exe' is important for Windows compatibility.
            full_command = f"powershell.exe -NoProfile -ExecutionPolicy Bypass -Command \"{command}\""
            result = subprocess.run(full_command, capture_output=True, text=True, check=True, encoding='utf-8')
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            error_message = f"PowerShell Error: {e.stderr.strip()}"
            self.update_status(error_message)
            return None
        except FileNotFoundError:
            self.update_status("Error: 'powershell.exe' not found. This script must be run on Windows.")
            return None

    def populate_dropdowns(self):
        """Populate the dropdowns with data from PowerShell."""
        # Get Languages
        lang_output = self.run_powershell("Get-WinUserLanguageList | ForEach-Object { $_.LanguageTag + ' (' + $_.EnglishName + ')' }")
        if lang_output:
            self.languages = lang_output.splitlines()
            self.lang_combo['values'] = self.languages
            # Try to set current language
            current_lang_tag = self.run_powershell("(Get-WinUILanguageOverride).Value")
            if not current_lang_tag:
                 current_lang_tag = self.run_powershell("(Get-Culture).Name")

            for lang in self.languages:
                if lang.startswith(current_lang_tag):
                    self.lang_combo.set(lang)
                    break

        # Get Timezones
        tz_output = self.run_powershell("Get-TimeZone -ListAvailable | ForEach-Object { $_.Id }")
        if tz_output:
            self.timezones = tz_output.splitlines()
            self.tz_combo['values'] = self.timezones
            # Set current timezone
            current_tz = self.run_powershell("(Get-TimeZone).Id")
            if current_tz in self.timezones:
                self.tz_combo.set(current_tz)

        # Populate Region and Format dropdowns
        self.region_combo['values'] = self.regions
        self.format_combo['values'] = self.formats

        # Set current region
        current_region = self.run_powershell("(Get-WinSystemLocale).Name")
        if current_region in self.regions:
            self.region_combo.set(current_region)

        # Set current format
        current_format = self.run_powershell("(Get-Culture).Name")
        if current_format in self.formats:
            self.format_combo.set(current_format)


    def get_common_cultures(self):
        """Returns a hardcoded list of common cultures for region/format."""
        # It's complex to get a user-friendly list of all possible locales.
        # A curated list is better for the UI.
        return [
            "af-ZA", "ar-SA", "az-Latn-AZ", "be-BY", "bg-BG", "bn-BD", "ca-ES",
            "cs-CZ", "cy-GB", "da-DK", "de-DE", "el-GR", "en-GB", "en-US",
            "es-ES", "es-MX", "et-EE", "eu-ES", "fa-IR", "fi-FI", "fr-CA",
            "fr-FR", "ga-IE", "he-IL", "hi-IN", "hr-HR", "hu-HU", "hy-AM",
            "id-ID", "is-IS", "it-IT", "ja-JP", "ka-GE", "kk-KZ", "ko-KR",
            "lt-LT", "lv-LV", "mi-NZ", "mk-MK", "ms-MY", "mt-MT", "nb-NO",
            "nl-NL", "pl-PL", "pt-BR", "pt-PT", "ro-RO", "ru-RU", "sk-SK",
            "sl-SI", "sq-AL", "sr-Latn-RS", "sv-SE", "ta-IN", "th-TH",
            "tr-TR", "uk-UA", "ur-PK", "vi-VN", "zh-CN", "zh-TW"
        ]

    def apply_settings(self):
        """The main function to apply all selected settings."""
        self.update_status("Applying settings...")
        commands = []

        # 1. Set Language
        selected_lang_full = self.lang_combo.get()
        if selected_lang_full:
            lang_code = selected_lang_full.split(" ")[0]
            commands.append(f"Set-WinUILanguageOverride -Language '{lang_code}'")

        # 2. Set Time Zone
        selected_tz = self.tz_combo.get()
        if selected_tz:
            commands.append(f"Set-TimeZone -Id '{selected_tz}'")

        # 3. Set Regional Format (Culture)
        selected_format = self.format_combo.get()
        if selected_format:
            commands.append(f"Set-Culture '{selected_format}'")

        # 4. Set Region (System Locale) - This requires a restart
        selected_region = self.region_combo.get()
        if selected_region:
            commands.append(f"Set-WinSystemLocale '{selected_region}'")

        # Execute commands
        for command in commands:
            self.update_status(f"Executing: {command}")
            output = self.run_powershell(command)
            if output is None: # An error occurred
                messagebox.showerror("Error", f"Failed to execute: {command}")
                return # Stop processing

        # 5. Copy settings if checked
        copy_welcome_val = self.copy_welcome.get()
        copy_new_user_val = self.copy_new_user.get()
        if copy_welcome_val or copy_new_user_val:
            copy_command = f"Copy-UserInternationalSettingsToSystem -WelcomeScreen ${copy_welcome_val} -NewUser ${copy_new_user_val}"
            self.update_status(f"Executing: {copy_command}")
            output = self.run_powershell(copy_command)
            if output is None:
                messagebox.showerror("Error", f"Failed to execute copy command. This requires admin rights.")
                return

        self.update_status("Settings applied successfully! A restart is required for all changes to take effect.")
        messagebox.showinfo("Success", "Settings applied successfully!\nA restart is required for all changes to take effect.")

    def update_status(self, message):
        self.status_label.config(text=message)
        self.update_idletasks() # Force UI update

def is_admin():
    """Check for administrator privileges."""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def run_as_admin():
    """Re-run the script with administrator privileges."""
    if sys.platform == 'win32':
        # Re-launch the script with admin rights
        ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, " ".join(sys.argv), None, 1)

def check_and_install_dependencies():
    """Checks for ttkbootstrap, installs it if missing, and restarts the script."""
    try:
        import ttkbootstrap
        return True
    except ImportError:
        # Hide the root window while installing
        root = tk.Tk()
        root.withdraw()

        user_choice = messagebox.askyesno(
            "Dependency Missing",
            "The required 'ttkbootstrap' library is not installed.\n\nDo you want to install it now?"
        )

        if user_choice:
            try:
                messagebox.showinfo("Installation", "Installing 'ttkbootstrap'... Please wait.", parent=root)
                # Use pip to install the package
                subprocess.check_call([sys.executable, "-m", "pip", "install", "ttkbootstrap"])

                # Ask to restart the script
                messagebox.showinfo("Installation Complete", "The library has been installed. The application will now restart.", parent=root)

                # Restart the script
                os.execv(sys.executable, ['python'] + sys.argv)

            except subprocess.CalledProcessError:
                messagebox.showerror("Installation Failed", "Could not install 'ttkbootstrap'. Please install it manually using 'pip install ttkbootstrap'.", parent=root)
                return False
            finally:
                root.destroy()

        return False # Exit if user says no or if installation fails

if __name__ == "__main__":
    # First, check for dependencies. This doesn't require admin.
    if not check_and_install_dependencies():
        sys.exit() # Exit if dependencies are not met

    # Second, check for admin rights.
    if not is_admin():
        run_as_admin()
    else:
        # If we have dependencies and admin rights, run the app.
        app = WinSettingsChanger()
        app.mainloop()
