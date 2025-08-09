import tkinter as tk
from tkinter import ttk, messagebox
import ttkbootstrap as tb
import subprocess
import ctypes
import sys
import os
import json

class WinSettingsChanger(tb.Window):
    def __init__(self):
        super().__init__(themename="flatly")
        self.title("Windows Settings Changer")
        self.geometry("600x500")
        self.resizable(False, False)

        # This will hold the data for our dropdowns
        self.languages = {} # From DisplayName to language code
        self.timezones = {} # From DisplayName to ID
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
        """Executes a PowerShell command and returns the output, ensuring UTF-8 encoding."""
        try:
            # Force PowerShell to use UTF-8 for its output.
            # This is crucial for handling non-English characters correctly.
            ps_command = f"$OutputEncoding = [System.Text.Encoding]::UTF8; {command}"
            full_command = f"powershell.exe -NoProfile -ExecutionPolicy Bypass -Command \"{ps_command}\""

            result = subprocess.run(
                full_command,
                capture_output=True,
                text=True,
                check=True,
                encoding='utf-8',
                errors='ignore' # Ignore rare decoding errors that might still slip through
            )
            return result.stdout.strip()
        except subprocess.CalledProcessError as e:
            error_message = f"PowerShell Error: {e.stderr.strip()}"
            self.update_status(error_message)
            return None
        except FileNotFoundError:
            self.update_status("Error: 'powershell.exe' not found. This script must be run on Windows.")
            return None
        except Exception as e:
            # Catch any other unexpected errors
            self.update_status(f"An unexpected error occurred: {e}")
            return None

    def populate_dropdowns(self):
        """Populate the dropdowns with data from PowerShell."""
        # Get Languages
        self.update_status("Loading language list...")
        installed_lang_output = self.run_powershell("Get-WinUserLanguageList | Select-Object -Property LanguageTag, EnglishName | ConvertTo-Json")
        installed_languages = {}
        if installed_lang_output:
            try:
                installed_data = json.loads(installed_lang_output)
                if not isinstance(installed_data, list):
                    installed_data = [installed_data]
                installed_languages = {item['LanguageTag']: item['EnglishName'] for item in installed_data}
            except json.JSONDecodeError:
                self.update_status("Error: Could not parse installed languages.")

        all_available_languages = self.get_available_languages()
        combined_lang_list = []
        for display_name, code in all_available_languages.items():
            self.languages[display_name] = code
            if code in installed_languages:
                combined_lang_list.append(f"{display_name} (installed)")
            else:
                combined_lang_list.append(display_name)

        self.lang_combo['values'] = sorted(combined_lang_list)

        # Try to set current language
        current_lang_tag = self.run_powershell("(Get-WinUILanguageOverride).Value")
        if not current_lang_tag:
                current_lang_tag = self.run_powershell("(Get-Culture).Name")

        for display_name, code in self.languages.items():
            if code == current_lang_tag:
                # Find the corresponding entry in the combobox list (might have "(installed)")
                if f"{display_name} (installed)" in self.lang_combo['values']:
                    self.lang_combo.set(f"{display_name} (installed)")
                elif display_name in self.lang_combo['values']:
                    self.lang_combo.set(display_name)
                break
        self.update_status("Ready.")

        # Get Timezones
        tz_command = "Get-TimeZone -ListAvailable | Select-Object -Property Id, DisplayName | ConvertTo-Json"
        tz_output = self.run_powershell(tz_command)
        if tz_output:
            try:
                tz_data = json.loads(tz_output)
                # If only one timezone is returned, it's not a list
                if not isinstance(tz_data, list):
                    tz_data = [tz_data]

                self.timezones = {tz['DisplayName']: tz['Id'] for tz in tz_data}
                sorted_tz_names = sorted(self.timezones.keys())
                self.tz_combo['values'] = sorted_tz_names

                # Set current timezone
                current_tz_id = self.run_powershell("(Get-TimeZone).Id")
                for display_name, tz_id in self.timezones.items():
                    if tz_id == current_tz_id:
                        self.tz_combo.set(display_name)
                        break
            except json.JSONDecodeError:
                self.update_status("Error: Could not parse timezone data.")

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

    def get_available_languages(self):
        """Returns a dictionary of all available language packs.
        Data parsed from Microsoft's documentation page."""
        return {
            "Arabic (Saudi Arabia)": "ar-SA", "Basque (Basque)": "eu-ES",
            "Bulgarian (Bulgaria)": "bg-BG", "Catalan (Catalan)": "ca-ES",
            "Chinese (Simplified, China)": "zh-CN", "Chinese (Traditional, Taiwan)": "zh-TW",
            "Croatian (Croatia)": "hr-HR", "Czech (Czech Republic)": "cs-CZ",
            "Danish (Denmark)": "da-DK", "Dutch (Netherlands)": "nl-NL",
            "English (United States)": "en-US", "English (United Kingdom)": "en-GB",
            "Estonian (Estonia)": "et-EE", "Finnish (Finland)": "fi-FI",
            "French (Canada)": "fr-CA", "French (France)": "fr-FR",
            "Galician (Galician)": "gl-ES", "German (Germany)": "de-DE",
            "Greek (Greece)": "el-GR", "Hebrew (Israel)": "he-IL",
            "Hungarian (Hungary)": "hu-HU", "Indonesian (Indonesia)": "id-ID",
            "Italian (Italy)": "it-IT", "Japanese (Japan)": "ja-JP",
            "Korean (Korea)": "ko-KR", "Latvian (Latvia)": "lv-LV",
            "Lithuanian (Lithuania)": "lt-LT", "Norwegian, Bokmål (Norway)": "nb-NO",
            "Polish (Poland)": "pl-PL", "Portuguese (Brazil)": "pt-BR",
            "Portuguese (Portugal)": "pt-PT", "Romanian (Romania)": "ro-RO",
            "Russian (Russia)": "ru-RU", "Serbian (Latin, Serbia)": "sr-Latn-RS",
            "Slovak (Slovakia)": "sk-SK", "Slovenian (Slovenia)": "sl-SI",
            "Spanish (Mexico)": "es-MX", "Spanish (Spain, International Sort)": "es-ES",
            "Swedish (Sweden)": "sv-SE", "Thai (Thailand)": "th-TH",
            "Turkish (Turkey)": "tr-TR", "Ukrainian (Ukraine)": "uk-UA",
            "Vietnamese (Vietnam)": "vi-VN", "Afrikaans (South Africa)": "af-ZA",
            "Albanian (Albania)": "sq-AL", "Amharic (Ethiopia)": "am-ET",
            "Armenian (Armenia)": "hy-AM", "Assamese (India)": "as-IN",
            "Azerbaijani (Latin, Azerbaijan)": "az-Latn-AZ", "Bangla (India)": "bn-IN",
            "Belarusian (Belarus)": "be-BY", "Bosnian (Latin, Bosnia and Herzegovina)": "bs-Latn-BA",
            "Cherokee (Cherokee)": "chr-Cher-US", "Filipino (Philippines)": "fil-PH",
            "Georgian (Georgia)": "ka-GE", "Gujarati (India)": "gu-IN",
            "Hindi (India)": "hi-IN", "Icelandic (Iceland)": "is-IS",
            "Irish (Ireland)": "ga-IE", "Kannada (India)": "kn-IN",
            "Kazakh (Kazakhstan)": "kk-KZ", "Khmer (Cambodia)": "km-KH",
            "Konkani (India)": "kok-IN", "Lao (Laos)": "lo-LA",
            "Luxembourgish (Luxembourg)": "lb-LU", "Macedonian (North Macedonia)": "mk-MK",
            "Malay (Malaysia)": "ms-MY", "Malayalam (India)": "ml-IN",
            "Maltese (Malta)": "mt-MT", "Maori (New Zealand)": "mi-NZ",
            "Marathi (India)": "mr-IN", "Mongolian (Cyrillic, Mongolia)": "mn-MN",
            "Nepali (Nepal)": "ne-NP", "Norwegian Nynorsk (Norway)": "nn-NO",
            "Odia (India)": "or-IN", "Persian (Iran)": "fa-IR",
            "Punjabi (India)": "pa-IN", "Quechua (Peru)": "quz-PE",
            "Scottish Gaelic (United Kingdom)": "gd-GB", "Serbian (Cyrillic, Bosnia and Herzegovina)": "sr-Cyrl-BA",
            "Serbian (Cyrillic, Serbia)": "sr-Cyrl-RS", "Sindhi (Arabic, Pakistan)": "sd-Arab-PK",
            "Sinhala (Sri Lanka)": "si-LK", "Tajik (Cyrillic, Tajikistan)": "tg-Cyrl-TJ",
            "Tamil (India)": "ta-IN", "Tatar (Russia)": "tt-RU",
            "Telugu (India)": "te-IN", "Turkmen (Turkmenistan)": "tk-TM",
            "Urdu (Pakistan)": "ur-PK", "Uyghur (People's Republic of China)": "ug-CN",
            "Uzbek (Latin, Uzbekistan)": "uz-Latn-UZ", "Valencian (Spain)": "ca-ES-valencia",
            "Welsh (United Kingdom)": "cy-GB"
        }

    def apply_settings(self):
        """The main function to apply all selected settings."""
        self.update_status("Applying settings...")
        commands = []

        # 1. Set Language
        selected_lang_str = self.lang_combo.get()
        if selected_lang_str:
            is_installed = "(installed)" in selected_lang_str
            clean_display_name = selected_lang_str.replace(" (installed)", "").strip()

            if clean_display_name in self.languages:
                lang_code = self.languages[clean_display_name]

                if not is_installed:
                    self.update_status(f"Installing language: {clean_display_name}... This may take several minutes.")
                    install_command = f"Install-Language {lang_code}"
                    install_output = self.run_powershell(install_command)
                    if install_output is None:
                        messagebox.showerror("Error", f"Failed to install language pack: {lang_code}")
                        return # Stop processing
                    self.update_status(f"Successfully installed {clean_display_name}.")

                commands.append(f"Set-WinUILanguageOverride -Language '{lang_code}'")

        # 2. Set Time Zone
        selected_tz_display_name = self.tz_combo.get()
        if selected_tz_display_name and selected_tz_display_name in self.timezones:
            tz_id = self.timezones[selected_tz_display_name]
            commands.append(f"Set-TimeZone -Id '{tz_id}'")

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

                # Inform the user and exit
                messagebox.showinfo("Installation Complete", "The library has been installed. Please run the script again.", parent=root)
                sys.exit(0) # Exit cleanly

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
