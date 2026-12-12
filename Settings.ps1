param([switch]$Audit, [switch]$Smoke)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
[Windows.Forms.Application]::EnableVisualStyles()

if (!$Audit -and !$Smoke) {
    $identity = [Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [Security.Principal.WindowsPrincipal]::new($identity)
    if (!$principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
        if ($PSCommandPath) {
            Start-Process "$PSHOME\powershell.exe" -Verb RunAs -ArgumentList "-NoProfile -STA -ExecutionPolicy Bypass -File ""$PSCommandPath"""
        } else {
            Start-Process $env:WSC_FILE -Verb RunAs
        }
        return
    }
}

$worker = {
    param($p, $apply)
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue'
    $intl = 'HKCU:\Control Panel\International'
    $bar = 'HKCU:\Software\Microsoft\CTF\LangBar'
    $theme = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Themes\Personalize'
    $tag = $p.Language
    $tip = '{0:X4}:{1}' -f ([cultureinfo]$tag).KeyboardLayoutId, $p.Keyboard
    $formats = [ordered]@{
        sShortDate = $p.Date
        sLongDate = $p.LongDate
        sShortTime = $p.Time
        sTimeFormat = $p.LongTime
        iFirstDayOfWeek = [string]$p.Day
    }
    function Test-Pack {
        $pack = (Get-InstalledLanguage) | Where-Object LanguageId -eq $tag
        return [bool]($pack -and $pack.LanguagePacks -and "$($pack.LanguagePacks)" -ne 'None')
    }
    function Compare-Setting($name, $value, $expected) {
        if ([string]$value -eq [string]$expected) {
            "OK    $name  ·  $expected"
        } else {
            if ($null -eq $value) { $value = 'non défini' }
            "ÉCART    $name  ·  $value  →  $expected"
        }
    }

    if ($apply) {
        if ($p.Keyboard -notmatch '^[0-9A-F]{8}$') { throw 'Clavier incorrect.' }
        if (!(Test-Pack)) {
            Install-Language -Language $tag -ExcludeFeatures:(!$p.Features) | Out-Null
            if (!(Test-Pack)) { throw "Pack $tag indisponible. Vérifiez Windows Update et votre édition de Windows." }
        }
        Set-SystemPreferredUILanguage -Language $tag
        $list = New-WinUserLanguageList -Language $tag
        $list[0].InputMethodTips.Clear()
        $list[0].InputMethodTips.Add($tip)
        Set-WinUserLanguageList -LanguageList $list -Force
        Set-WinDefaultInputMethodOverride -InputTip $tip
        Set-WinUILanguageOverride -Language $tag
        Set-WinCultureFromLanguageListOptOut -OptOut $true
        Set-Culture -CultureInfo $p.Culture
        Set-WinSystemLocale -SystemLocale $p.Locale
        Set-WinHomeLocation -GeoId ([Globalization.RegionInfo]::new($p.Locale).GeoId)
        Set-TimeZone -Id $p.Zone
        foreach ($key in $formats.Keys) {
            Set-ItemProperty $intl -Name $key -Value $formats[$key]
        }
        Set-WinLanguageBarOption -UseLegacyLanguageBar
        if (!(Test-Path $bar)) { New-Item $bar -Force | Out-Null }
        New-ItemProperty $bar ShowStatus -PropertyType DWord -Value 3 -Force | Out-Null
        if ($p.Theme -ge 0) {
            if (!(Test-Path $theme)) { New-Item $theme -Force | Out-Null }
            foreach ($key in 'AppsUseLightTheme','SystemUsesLightTheme') {
                New-ItemProperty $theme $key -PropertyType DWord -Value $p.Theme -Force | Out-Null
            }
        }
        if ($p.Welcome -or $p.NewUser) {
            Copy-UserInternationalSettingsToSystem -WelcomeScreen $p.Welcome -NewUser $p.NewUser
        }
    }

    Compare-Setting "Pack $tag" (Test-Pack) $true
    Compare-Setting 'Affichage système' (Get-SystemPreferredUILanguage) $tag
    Compare-Setting 'Affichage du compte' (Get-WinUILanguageOverride).Name $tag
    Compare-Setting 'Interface active' (Get-UICulture).Name $tag
    $list = Get-WinUserLanguageList
    Compare-Setting 'Langues du compte' ($list.LanguageTag -join ', ') $tag
    Compare-Setting 'Claviers' ($list.InputMethodTips -join ', ') $tip
    $default = Get-WinDefaultInputMethodOverride
    $override = if ($default) {
        $default.PSObject.Properties.Value | Where-Object { $_ -match '^[0-9A-F]{4}:[0-9A-F]{8}$' } | Select-Object -First 1
        if ($default -is [string]) { $default }
    }
    Compare-Setting 'Clavier par défaut' $override $tip
    Compare-Setting 'Barre classique' (Get-WinLanguageBarOption).IsLegacyLanguageBar $true
    $visibility = if (Test-Path $bar) { (Get-ItemProperty $bar).ShowStatus }
    Compare-Setting 'Sélecteur masqué' $visibility 3
    Compare-Setting 'Paramètres système' (Get-WinSystemLocale).Name $p.Locale
    Compare-Setting 'Pays (GeoID)' (Get-WinHomeLocation).GeoId ([Globalization.RegionInfo]::new($p.Locale).GeoId)
    Compare-Setting 'Fuseau' (Get-TimeZone).Id $p.Zone
    $values = Get-ItemProperty $intl
    Compare-Setting 'Formats régionaux' $values.LocaleName $p.Culture
    foreach ($key in $formats.Keys) { Compare-Setting $key $values.$key $formats[$key] }
    if ($p.Theme -ge 0) {
        $values = Get-ItemProperty $theme
        Compare-Setting 'Thème des applications' $values.AppsUseLightTheme $p.Theme
        Compare-Setting 'Thème Windows' $values.SystemUsesLightTheme $p.Theme
    }
}

$fr = @{
    Language = 'fr-FR'; Keyboard = '0000040C'; Locale = 'fr-FR'; Culture = 'fr-FR'
    Zone = 'Romance Standard Time'; Theme = -1; Day = 0
    Date = 'dd/MM/yyyy'; LongDate = 'dddd d MMMM yyyy'; Time = 'HH:mm'; LongTime = 'HH:mm:ss'
}
if ($Audit) { & $worker $fr $false; return }


$form = [Windows.Forms.Form]::new()
$form.Text = 'Windows Settings Changer'
$form.Font = [Drawing.Font]::new('Segoe UI', 10)
$form.ClientSize = [Drawing.Size]::new(740, 670)
$form.AutoScroll = $true
$form.StartPosition = 'CenterScreen'
$form.BackColor = [Drawing.Color]::WhiteSmoke
function Add-Control($type, $label, $x, $y, $width, $height=28) {
    $c = New-Object "Windows.Forms.$type"
    $c.SetBounds($x,$y,$width,$height)
    $c.Text = $label
    $form.Controls.Add($c)
    return $c
}
$fields = @{}
function Add-Choice($key, $label, $items, $index) {
    $x = 18 + ($index % 2)*355
    $y = 48 + [math]::Floor($index/2)*58
    $null = Add-Control Label $label $x $y 345 22
    $box = Add-Control ComboBox '' $x ($y+22) 340
    $box.DropDownStyle = 'DropDownList'
    $box.Items.AddRange([object[]]$items)
    $box.SelectedIndex = 0
    $fields[$key] = $box
}
$title = Add-Control Label 'Langue et région de Windows' 18 9 480 36
$title.Font = [Drawing.Font]::new('Segoe UI Semibold',15)
$reset = Add-Control Button 'Rétablir le profil France' 497 8 216 34
$cultures = @('fr-FR') + @([cultureinfo]::GetCultures('SpecificCultures') |
    Where-Object { $_.Name -ne 'fr-FR' -and $_.LCID -ne 4096 } | Sort-Object Name | ForEach-Object Name)
$keyboards = @('0000040C  Français (AZERTY)') + @(Get-ChildItem 'HKLM:\SYSTEM\CurrentControlSet\Control\Keyboard Layouts' |
    Where-Object { $_.PSChildName -match '^[0-9A-F]{8}$' -and $_.PSChildName -ne '0000040C' -and $_.GetValue('Layout File') -like '*.dll' } |
    ForEach-Object { "$($_.PSChildName)  $($_.GetValue('Layout Text'))" })
$zones = @($fr.Zone) + @(Get-TimeZone -ListAvailable | Where-Object Id -ne $fr.Zone | ForEach-Object Id)
Add-Choice Language 'Langue d''affichage' $cultures 0
Add-Choice Keyboard 'Clavier unique' $keyboards 1
Add-Choice Locale 'Pays et langue système' $cultures 2
Add-Choice Culture 'Format régional' $cultures 3
Add-Choice Zone 'Fuseau horaire (Paris par défaut)' $zones 4
Add-Choice Day 'Premier jour' @('Lundi','Mardi','Mercredi','Jeudi','Vendredi','Samedi','Dimanche') 5
Add-Choice Date 'Date courte' @($fr.Date,'yyyy-MM-dd','MM/dd/yyyy','dd.MM.yyyy') 6
Add-Choice LongDate 'Date longue' @($fr.LongDate,'d MMMM yyyy','dddd, MMMM d, yyyy') 7
Add-Choice Time 'Heure courte' @($fr.Time,'H:mm','hh:mm tt') 8
Add-Choice LongTime 'Heure longue' @($fr.LongTime,'H:mm:ss','hh:mm:ss tt') 9
Add-Choice Theme 'Thème' @('Conserver','Sombre','Clair') 10
Add-Choice Finish 'Après application' @('Rester ouvert','Redémarrer','Éteindre') 11
$features = Add-Control CheckBox 'Inclure les fonctions facultatives si le pack doit être installé' 18 397 690
$welcome = Add-Control CheckBox 'Copier vers l''écran de connexion' 18 425 340
$newUser = Add-Control CheckBox 'Copier vers les nouveaux comptes' 373 425 350
$verify = Add-Control Button 'Vérifier' 18 460 130 36
$save = Add-Control Button 'Appliquer et vérifier' 157 460 185 36
$save.BackColor = [Drawing.Color]::FromArgb(0,89,163)
$save.ForeColor = [Drawing.Color]::White
$status = Add-Control Label '' 355 468 370
$report = Add-Control TextBox '' 18 505 695 150
$report.Multiline = $true
$report.ReadOnly = $true
$report.ScrollBars = 'Vertical'
$report.Height = 150

function Read-Profile {
    $p = @{}
    foreach ($key in $fields.Keys) { $p[$key] = $fields[$key].SelectedItem }
    $p.Keyboard = $p.Keyboard.Substring(0,8)
    $p.Day = $fields.Day.SelectedIndex
    $p.Theme = $fields.Theme.SelectedIndex - 1
    $p.Features = $features.Checked
    $p.Welcome = $welcome.Checked
    $p.NewUser = $newUser.Checked
    return $p
}
foreach ($box in $fields.Values) {
    $box.Add_SelectedIndexChanged({
        $status.Text = 'Profil modifié — relancez la vérification'
        $report.Clear()
    })
}
$reset.Add_Click({
    foreach ($box in $fields.Values) { $box.SelectedIndex = 0 }
    $features.Checked = $welcome.Checked = $newUser.Checked = $false
    Start-Check $false
})
$timer = [Windows.Forms.Timer]::new()
$timer.Interval = 200
function Start-Check([bool]$apply) {
    $p = Read-Profile
    if ($apply) {
        $msg = "Remplacer les langues et claviers du compte par $($p.Language) / $($p.Keyboard), masquer le sélecteur et appliquer les réglages système ? Vérifiez que vous pourrez saisir votre mot de passe avec ce clavier."
        if ([Windows.Forms.MessageBox]::Show($msg,'Confirmer','YesNo','Warning','Button2') -ne 'Yes') { return }
    }
    $script:writing = $apply
    $form.Controls | Where-Object { $_ -isnot [Windows.Forms.Label] -and $_ -ne $report } | ForEach-Object { $_.Enabled = $false }
    $status.Text = if ($apply) { 'Application en cours…' } else { 'Vérification en cours…' }
    $report.Text = 'Un téléchargement Windows Update peut prendre plusieurs minutes.'
    $script:pipe = [powershell]::Create()
    $null = $pipe.AddScript($worker.ToString()).AddArgument($p).AddArgument($apply)
    $script:pending = $pipe.BeginInvoke()
    $timer.Start()
}
$timer.Add_Tick({
    if (!$pending.IsCompleted) { return }
    $timer.Stop()
    try {
        $lines = $pipe.EndInvoke($pending)
        if ($pipe.Streams.Error.Count) { throw ($pipe.Streams.Error -join [Environment]::NewLine) }
        $report.Lines = [string[]]$lines
        $count = @($lines | Where-Object { $_ -like 'ÉCART*' }).Count
        $status.Text = if ($count) { "$count écart(s) avec le profil sélectionné" } else { 'Tous les contrôles sont conformes' }
        if ($writing) {
            $report.Text = "Redémarrez puis vérifiez à nouveau les paramètres actifs." + [Environment]::NewLine + $report.Text
            $action = $fields.Finish.SelectedIndex
            if ($action -and [Windows.Forms.MessageBox]::Show("$($fields.Finish.Text) maintenant ? Enregistrez vos documents. Écarts détectés : $count.",'Confirmation','YesNo','Question','Button2') -eq 'Yes') {
                $flag = if ($action -eq 1) { '/r' } else { '/s' }
                & "$env:SystemRoot\System32\shutdown.exe" $flag /t 0
            }
        }
        $script:passed = $lines.Count -ge 18
    } catch {
        $status.Text = 'Opération interrompue'
        $report.Text = $_.Exception.Message
        if ($writing) { $report.AppendText(" Certaines modifications peuvent déjà être appliquées. Relancez la vérification.") }
    } finally {
        $pipe.Dispose()
        foreach ($control in $form.Controls) { $control.Enabled = $true }
    }
})
$form.Add_FormClosing({ if ($timer.Enabled) { $_.Cancel = $true } })
$verify.Add_Click({ Start-Check $false })
$save.Add_Click({ Start-Check $true })
if ($Smoke) {
    $profileValues = Read-Profile
    foreach ($key in $fr.Keys) {
        if ($profileValues[$key] -ne $fr[$key]) { throw "Profil incorrect : $key" }
    }
    Start-Check $false
    while ($timer.Enabled) { [Windows.Forms.Application]::DoEvents(); Start-Sleep -Milliseconds 50 }
    if (!$passed) { Write-Output $report.Text; exit 1 }
    Write-Output $report.Text
} else {
    $form.Add_Shown({ Start-Check $false })
    [void]$form.ShowDialog()
}
$timer.Dispose()
$form.Dispose()
