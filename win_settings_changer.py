import tkinter as tk
from tkinter import ttk, messagebox
import ttkbootstrap as tb
import subprocess
import ctypes
import sys
import os
import json
import threading
from tkinter.constants import ANCHOR

class WinSettingsChanger(tb.Window):
    def __init__(self):
        super().__init__(themename="flatly")
        self.title("Windows Settings Changer")
        self.geometry("600x750")
        self.resizable(False, True)

        # This will hold the data for our dropdowns
        self.languages = {} # From DisplayName to language code
        self.keyboards = {} # From name to ID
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
        self.lang_combo.bind("<<ComboboxSelected>>", self.update_keyboard_dropdown)

        # --- Row 1: Keyboard Layout ---
        tb.Label(main_frame, text="Keyboard Layout:", font=("Helvetica", 10, "bold")).grid(row=1, column=0, sticky="w", pady=5)
        self.keyboard_combo = tb.Combobox(main_frame, state="readonly", width=40)
        self.keyboard_combo.grid(row=1, column=1, sticky="ew", padx=10)

        # --- Language Install Options ---
        lang_opts_frame = tb.Labelframe(main_frame, text="Language Installation Options", padding=10)
        lang_opts_frame.grid(row=2, column=0, columnspan=2, pady=(5, 10), sticky="ew")

        self.install_optional_features = tk.BooleanVar(value=True)
        tb.Checkbutton(lang_opts_frame, text="Install optional features (Speech, Handwriting, etc.)", variable=self.install_optional_features).pack(anchor="w")

        # --- Row 3: Time Zone ---
        tb.Label(main_frame, text="Time Zone:", font=("Helvetica", 10, "bold")).grid(row=3, column=0, sticky="w", pady=5)
        self.tz_combo = tb.Combobox(main_frame, state="readonly", width=40)
        self.tz_combo.grid(row=3, column=1, sticky="ew", padx=10)

        # --- Row 4: Region ---
        tb.Label(main_frame, text="Region (System Locale):", font=("Helvetica", 10, "bold")).grid(row=4, column=0, sticky="w", pady=5)
        self.region_combo = tb.Combobox(main_frame, state="readonly", width=40)
        self.region_combo.grid(row=4, column=1, sticky="ew", padx=10)

        # --- Row 5: Regional Format ---
        tb.Label(main_frame, text="Regional Format (Culture):", font=("Helvetica", 10, "bold")).grid(row=5, column=0, sticky="w", pady=5)
        self.format_combo = tb.Combobox(main_frame, state="readonly", width=40)
        self.format_combo.grid(row=5, column=1, sticky="ew", padx=10)

        # --- Date & Time Formats ---
        dt_frame = tb.Labelframe(main_frame, text="Date & Time Formats", padding=10)
        dt_frame.grid(row=6, column=0, columnspan=2, pady=10, sticky="ew")

        tb.Label(dt_frame, text="Short date:").grid(row=0, column=0, sticky="w", pady=2)
        self.short_date_combo = tb.Combobox(dt_frame, values=["M/d/yyyy", "dd/MM/yyyy", "yyyy-MM-dd", "d/M/yy"])
        self.short_date_combo.grid(row=0, column=1, sticky="ew", padx=5)

        tb.Label(dt_frame, text="Short time:").grid(row=1, column=0, sticky="w", pady=2)
        self.short_time_combo = tb.Combobox(dt_frame, values=["h:mm tt", "HH:mm", "H:mm"])
        self.short_time_combo.grid(row=1, column=1, sticky="ew", padx=5)

        tb.Label(dt_frame, text="First day of week:").grid(row=2, column=0, sticky="w", pady=2)
        self.first_day_combo = tb.Combobox(dt_frame, state="readonly", values=["Sunday", "Monday", "Saturday"])
        self.first_day_combo.grid(row=2, column=1, sticky="ew", padx=5)

        # --- Separator and Theme ---
        tb.Separator(main_frame, orient='horizontal').grid(row=7, columnspan=2, pady=10, sticky="ew")

        tb.Label(main_frame, text="Windows Theme:", font=("Helvetica", 10, "bold")).grid(row=8, column=0, sticky="w", pady=5)
        self.theme_combo = tb.Combobox(main_frame, state="readonly", values=["Light", "Dark"], width=40)
        self.theme_combo.grid(row=8, column=1, sticky="ew", padx=10)

        # --- Advanced Options ---
        adv_frame = tb.Labelframe(main_frame, text="Advanced Copy Options", padding=15)
        adv_frame.grid(row=9, column=0, columnspan=2, pady=20, sticky="ew")

        self.copy_welcome = tk.BooleanVar()
        self.copy_new_user = tk.BooleanVar()

        tb.Checkbutton(adv_frame, text="Copy settings to Welcome screen and system accounts", variable=self.copy_welcome).pack(anchor="w")
        tb.Checkbutton(adv_frame, text="Copy settings to new user accounts", variable=self.copy_new_user).pack(anchor="w")

        # --- Final Options ---
        final_opts_frame = tb.Frame(main_frame)
        final_opts_frame.grid(row=10, column=0, columnspan=2, pady=10, sticky="ew")

        checkbox_opts_frame = tb.Frame(final_opts_frame)
        checkbox_opts_frame.pack(side="left")

        self.shutdown_var = tk.BooleanVar()
        tb.Checkbutton(checkbox_opts_frame, text="Arrêt automatique après application des paramètres", variable=self.shutdown_var).pack(anchor="w")

        self.reboot_var = tk.BooleanVar()
        tb.Checkbutton(checkbox_opts_frame, text="Reboot Automatique", variable=self.reboot_var).pack(anchor="w")

        self.apply_button = tb.Button(final_opts_frame, text="Apply Settings", command=self.apply_settings, bootstyle="primary")
        self.apply_button.pack(side="right")

        # --- Progress Bar and Status ---
        self.progress = tb.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=11, column=0, columnspan=2, sticky="ew", pady=5)

        self.status_label = tb.Label(main_frame, text="Ready. Requires Administrator rights.", wraplength=550, justify=tk.LEFT)
        self.status_label.grid(row=12, column=0, columnspan=2, pady=10, sticky="w")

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

        # Initial population of keyboard dropdown
        self.update_keyboard_dropdown()

        # Get current theme
        theme_cmd = "Get-ItemProperty -Path 'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize' -Name AppsUseLightTheme -ErrorAction SilentlyContinue | Select-Object -ExpandProperty AppsUseLightTheme"
        theme_output = self.run_powershell(theme_cmd)
        if theme_output == "1":
            self.theme_combo.set("Light")
        elif theme_output == "0":
            self.theme_combo.set("Dark")

        # Get current date/time formats
        reg_path = "'HKCU:\\Control Panel\\International'"
        self.short_date_combo.set(self.run_powershell(f"Get-ItemProperty -Path {reg_path} -Name sShortDate -ErrorAction SilentlyContinue | Select-Object -ExpandProperty sShortDate"))
        self.short_time_combo.set(self.run_powershell(f"Get-ItemProperty -Path {reg_path} -Name sShortTime -ErrorAction SilentlyContinue | Select-Object -ExpandProperty sShortTime"))

        first_day_map = {"0": "Monday", "1": "Tuesday", "2": "Wednesday", "3": "Thursday", "4": "Friday", "5": "Saturday", "6": "Sunday"}
        first_day_val = self.run_powershell(f"Get-ItemProperty -Path {reg_path} -Name iFirstDayOfWeek -ErrorAction SilentlyContinue | Select-Object -ExpandProperty iFirstDayOfWeek")
        if first_day_val in first_day_map:
            self.first_day_combo.set(first_day_map[first_day_val])


    def update_keyboard_dropdown(self, event=None):
        """Populate the keyboard dropdown based on the selected language."""
        self.keyboard_combo.set('')
        self.keyboard_combo['values'] = []

        selected_lang_str = self.lang_combo.get()
        if not selected_lang_str:
            return

        clean_display_name = selected_lang_str.replace(" (installed)", "").strip()
        if clean_display_name not in self.languages:
            return

        lang_code = self.languages[clean_display_name]
        self.update_status(f"Loading keyboards for {lang_code}...")

        # Use a reliable hardcoded list of keyboards instead of a registry query
        all_keyboards = self.get_available_keyboards()
        if not all_keyboards:
            self.update_status(f"Error: No keyboard layouts are defined in the application.")
            return

        self.keyboards = all_keyboards
        sorted_keyboard_names = sorted(self.keyboards.keys())
        self.keyboard_combo['values'] = sorted_keyboard_names

        default_found = False
        installed_keyboards_cmd = f"$lang = Get-WinUserLanguageList | Where-Object {{ $_.LanguageTag -eq '{lang_code}' }}; if ($lang) {{ $lang.InputMethods | ForEach-Object {{ $_.Id }} | ConvertTo-Json }}"
        installed_keyboards_output = self.run_powershell(installed_keyboards_cmd)

        if installed_keyboards_output:
            try:
                installed_ids = json.loads(installed_keyboards_output)
                if not isinstance(installed_ids, list):
                    installed_ids = [installed_ids]

                if installed_ids:
                    default_keyboard_id = installed_ids[0].split(":")[-1]
                    for name, k_id in self.keyboards.items():
                        if k_id.lower() == default_keyboard_id.lower():
                            self.keyboard_combo.set(name)
                            default_found = True
                            break
            except (json.JSONDecodeError, IndexError):
                pass

        if not default_found and sorted_keyboard_names:
            self.keyboard_combo.set(sorted_keyboard_names[0])

        self.update_status("Ready.")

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

    def get_available_keyboards(self):
        """Returns a hardcoded dictionary of keyboard layouts."""
        return {
            'Albanian': '0000041c', 'Arabic (101)': '00000401', 'Arabic (102)': '00010401',
            'Armenian Eastern (Legacy)': '0000042b', 'Assamese - INSCRIPT': '0000044d',
            'Azerbaijani (Standard)': '0001042c', 'Azerbaijani Cyrillic': '0000082c',
            'Bangla': '00000445', 'Bangla - INSCRIPT (Legacy)': '00010445',
            'Bashkir': '0000046d', 'Belarusian': '00000423', 'Belgian (Comma)': '0001080c',
            'Belgian French': '0000080c', 'Bosnian (Cyrillic)': '0000201a',
            'Bulgarian': '00030402', 'Bulgarian (Latin)': '00010402',
            'Canadian French': '00001009', 'Canadian Multilingual Standard': '00011009',
            'Central Kurdish': '00000492', 'Cherokee Nation': '0000045c',
            'Chinese (Simplified) - US': '00000804', 'Chinese (Traditional) - US': '00000404',
            'Czech': '00000405', 'Czech (QWERTY)': '00010405', 'Danish': '00000406',
            'Devanagari - INSCRIPT': '00000439', 'Dutch': '00000413',
            'English (India)': '00004009', 'Estonian': '00000425', 'Faeroese': '00000438',
            'Finnish': '0000040b', 'French': '0000040c', 'Georgian (Legacy)': '00000437',
            'German': '00000407', 'Greek': '00000408', 'Greek (220)': '00010408',
            'Greenlandic': '0000046f', 'Gujarati': '00000447', 'Hausa': '00000468',
            'Hebrew': '0000040d', 'Hindi Traditional': '00010439', 'Hungarian': '0000040e',
            'Icelandic': '0000040f', 'Igbo': '00000470', 'Inuktitut - Latin': '0000085d',
            'Irish': '00001809', 'Italian': '00000410', 'Italian (142)': '00010410',
            'Japanese': '00000411', 'Kannada': '0000044b', 'Kazakh': '0000043f',
            'Khmer': '00000453', 'Korean': '00000412', 'Kyrgyz Cyrillic': '00000440',
            'Lao': '00000454', 'Latin American': '0000080a', 'Latvian': '00000426',
            'Lithuanian': '00010427', 'Luxembourgish': '0000046e', 'Macedonian': '0000042f',
            'Malayalam': '0000044c', 'Maltese 47-Key': '0000043a', 'Maori': '00000481',
            'Marathi': '0000044e', 'Mongolian Cyrillic': '00000450', 'Nepali': '00000461',
            'Norwegian': '00000414', 'Odia': '00000448', 'Pashto (Afghanistan)': '00000463',
            'Persian': '00000429', 'Polish (214)': '00010415', 'Polish (Programmers)': '00000415',
            'Portuguese': '00000816', 'Portuguese (Brazil ABNT)': '00000416',
            'Punjabi': '00000446', 'Romanian (Legacy)': '00000418',
            'Russian': '00000419', 'Sakha': '00000485', 'Scottish Gaelic': '00011809',
            'Serbian (Cyrillic)': '00000c1a', 'Serbian (Latin)': '0000081a',
            'Sesotho sa Leboa': '0000046c', 'Setswana': '00000432', 'Sinhala': '0000045b',
            'Slovak': '0000041b', 'Slovenian': '00000424', 'Sorbian Extended': '0001042e',
            'Spanish': '0000040a', 'Standard': '0000041a', 'Swedish': '0000041d',
            'Swiss French': '0000100c', 'Swiss German': '00000807', 'Syriac': '0000045a',
            'Tajik': '00000428', 'Tamil': '00000449', 'Tatar': '00010444',
            'Telugu': '0000044a', 'Thai Kedmanee': '0000041e', 'Tibetan (PRC)': '00000451',
            'Turkish F': '0001041f', 'Turkish Q': '0000041f', 'Turkmen': '00000442',
            'US': '00000409', 'Ukrainian': '00000422', 'United Kingdom': '00000809',
            'United States-Dvorak': '00010409', 'United States-International': '00020409',
            'Urdu': '00000420', 'Uyghur': '00010480', 'Uzbek Cyrillic': '00000843',
            'Vietnamese': '0000042a', 'Wolof': '00000488', 'Yoruba': '0000046a'
        }

    def apply_settings(self):
        """Starts the settings application process in a background thread."""
        self.apply_button.config(state="disabled")
        self.progress.start()
        self.update_status("Applying settings... Please wait, this could take a while... 🙂")

        thread = threading.Thread(target=self._threaded_apply_settings)
        thread.daemon = True
        thread.start()

    def _threaded_apply_settings(self):
        """The actual settings logic that runs in a background thread."""
        try:
            # This list will hold commands that are safe to run together.
            commands = []

            # --- Language Installation (if needed) ---
            selected_lang_str = self.lang_combo.get()
            if selected_lang_str:
                is_installed = "(installed)" in selected_lang_str
                clean_display_name = selected_lang_str.replace(" (installed)", "").strip()

                if clean_display_name in self.languages:
                    lang_code = self.languages[clean_display_name]

                    if not is_installed:
                        self.after(0, self.update_status, f"Installing language: {clean_display_name}... This may take several minutes.")
                        exclude_flag = "" if self.install_optional_features.get() else "-ExcludeFeatures"
                        install_command = f"Install-Language {lang_code} {exclude_flag}"
                        install_output = self.run_powershell(install_command)
                        if install_output is None:
                            self.after(0, messagebox.showerror, "Error", f"Failed to install language pack: {lang_code}")
                            self.after(0, self._finalize_ui, False)
                            return
                        self.after(0, self.update_status, f"Successfully installed {clean_display_name}.")

                    commands.append(f"Set-WinUILanguageOverride -Language '{lang_code}'")

            # --- Keyboard Settings ---
            selected_keyboard_name = self.keyboard_combo.get()
            if selected_lang_str and selected_keyboard_name:
                clean_display_name = selected_lang_str.replace(" (installed)", "").strip()
                lang_code = self.languages.get(clean_display_name)
                keyboard_id = self.keyboards.get(selected_keyboard_name)

                if lang_code and keyboard_id:
                    keyboard_script = f"""
                        $list = Get-WinUserLanguageList;
                        $lang = $list | Where-Object {{ $_.LanguageTag -eq '{lang_code}' }};
                        if ($lang) {{
                            $newKeyboard = '{lang_code}:{keyboard_id}';
                            $currentKeyboards = $lang.InputMethods;
                            $newKeyboardList = New-Object System.Collections.Generic.List[string];
                            $newKeyboardList.Add($newKeyboard);
                            foreach ($kb in $currentKeyboards) {{ if ($kb.Id -ne $newKeyboard) {{ $newKeyboardList.Add($kb.Id) }} }};
                            $lang.InputMethods.Clear();
                            $newKeyboardList | ForEach-Object {{ $lang.InputMethods.Add($_) }};
                            Set-WinUserLanguageList -LanguageList $list -Force;
                        }}
                    """
                    self.after(0, self.update_status, f"Setting keyboard for {lang_code}...")
                    output = self.run_powershell(keyboard_script)
                    if output is None:
                        self.after(0, messagebox.showerror, "Error", "Failed to set keyboard layout.")
                        self.after(0, self._finalize_ui, False)
                        return

            # --- Other Settings ---
            selected_tz_display_name = self.tz_combo.get()
            if selected_tz_display_name and selected_tz_display_name in self.timezones:
                tz_id = self.timezones[selected_tz_display_name]
                commands.append(f"Set-TimeZone -Id '{tz_id}'")

            selected_format = self.format_combo.get()
            if selected_format:
                commands.append(f"Set-Culture '{selected_format}'")

            selected_region = self.region_combo.get()
            if selected_region:
                commands.append(f"Set-WinSystemLocale '{selected_region}'")

            dt_reg_path = "'HKCU:\\Control Panel\\International'"
            short_date = self.short_date_combo.get()
            if short_date:
                commands.append(f"Set-ItemProperty -Path {dt_reg_path} -Name sShortDate -Value '{short_date}'")

            short_time = self.short_time_combo.get()
            if short_time:
                commands.append(f"Set-ItemProperty -Path {dt_reg_path} -Name sShortTime -Value '{short_time}'")

            first_day = self.first_day_combo.get()
            if first_day:
                day_map = {"Monday": "0", "Tuesday": "1", "Wednesday": "2", "Thursday": "3", "Friday": "4", "Saturday": "5", "Sunday": "6"}
                if first_day in day_map:
                    commands.append(f"Set-ItemProperty -Path {dt_reg_path} -Name iFirstDayOfWeek -Value '{day_map[first_day]}'")

            selected_theme = self.theme_combo.get()
            if selected_theme:
                theme_value = 1 if selected_theme == "Light" else 0
                theme_path = "'HKCU:\\Software\\Microsoft\\Windows\\CurrentVersion\\Themes\\Personalize'"
                commands.insert(0, f"if (!(Test-Path {theme_path})) {{ New-Item -Path {theme_path} -Force }}")
                commands.append(f"Set-ItemProperty -Path {theme_path} -Name AppsUseLightTheme -Value {theme_value}")
                commands.append(f"Set-ItemProperty -Path {theme_path} -Name SystemUsesLightTheme -Value {theme_value}")

            # Execute all collected commands
            for command in commands:
                self.after(0, self.update_status, f"Executing: {command.split(' ')[0]}...")
                output = self.run_powershell(command)
                if output is None and "New-Item" not in command:
                    self.after(0, messagebox.showerror, "Error", f"Failed to execute: {command}")
                    self.after(0, self._finalize_ui, False)
                    return

            # --- Advanced Copy Settings ---
            if self.copy_welcome.get() or self.copy_new_user.get():
                copy_command = f"Copy-UserInternationalSettingsToSystem -WelcomeScreen ${self.copy_welcome.get()} -NewUser ${self.copy_new_user.get()}"
                self.after(0, self.update_status, "Applying settings to system accounts...")
                output = self.run_powershell(copy_command)
                if output is None:
                    self.after(0, messagebox.showerror, "Error", "Failed to copy settings. This requires admin rights.")
                    self.after(0, self._finalize_ui, False)
                    return

            # --- Final Success ---
            self.after(0, self._finalize_ui, True)

        except Exception as e:
            self.after(0, messagebox.showerror, "An unexpected error occurred", str(e))
            self.after(0, self._finalize_ui, False)

    def _finalize_ui(self, success):
        """Called from the background thread to update the UI when done."""
        self.progress.stop()
        self.apply_button.config(state="normal")
        if success:
            self.update_status("Settings applied successfully! A restart is required for all changes to take effect.")
            if self.reboot_var.get():
                self.update_status("Rebooting now...")
                os.system("shutdown /r /t 1")
            elif self.shutdown_var.get():
                self.update_status("Shutting down now...")
                os.system("shutdown /s /t 1")
        else:
            self.update_status("An error occurred. Please check messages.")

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
