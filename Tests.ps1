# Tests Windows PowerShell, sans droits administrateur ni modification système.
$ErrorActionPreference = 'Stop'
. "$PSScriptRoot\Settings.ps1" -Audit | Out-Null
$state = @{ Installed = $false; Writes = @{} }
function Get-InstalledLanguage {
    if ($state.Installed) { [pscustomobject]@{LanguageId='fr-FR';LanguagePacks='LpCab'} }
}
function Install-Language { param($Language,[switch]$ExcludeFeatures)
    if ($Language -ne 'fr-FR' -or !$ExcludeFeatures) { throw 'Pack inattendu' }
    $state.Installed = $true
}
function Set-WinUserLanguageList { param($LanguageList,[switch]$Force)
    if (!$Force) { throw 'Confirmation interactive' }
    $state.List = $LanguageList
}
function Get-WinUserLanguageList { return ,$state.List }
function Set-WinDefaultInputMethodOverride { param($InputTip) $state.Tip = $InputTip }
function Get-WinDefaultInputMethodOverride { [pscustomobject]@{InputMethodTip=$state.Tip} }
function Set-WinLanguageBarOption { param([switch]$UseLegacyLanguageBar) $state.Legacy = $UseLegacyLanguageBar.IsPresent }
function Get-WinLanguageBarOption { [pscustomobject]@{IsLegacyLanguageBar=$state.Legacy} }
function Test-Path { return $true }
function New-Item { throw 'Création imprévue' }
function Set-ItemProperty { param($Path,$Name,$Value) $state.Writes[$Name]=$Value }
function New-ItemProperty { param($Path,$Name,$PropertyType,$Value,[switch]$Force) $state.Writes[$Name]=$Value }
function Get-ItemProperty { $state.Writes }
function Set-SystemPreferredUILanguage {}
function Set-WinUILanguageOverride {}
function Set-WinCultureFromLanguageListOptOut {}
function Set-Culture {}
function Set-WinSystemLocale {}
function Set-WinHomeLocation {}
function Set-TimeZone {}
function Copy-UserInternationalSettingsToSystem { param($WelcomeScreen,$NewUser) $state.Copy = $WelcomeScreen -and $NewUser }
$fr.Welcome = $fr.NewUser = $true
$fr.Theme = 0
$lines = & $worker $fr $true
if (!$state.Installed -or !$state.Copy -or !$state.Legacy -or $state.Writes.ShowStatus -ne 3 -or
    $state.Writes.SystemUsesLightTheme -ne 0 -or $state.Tip -ne '040C:0000040C' -or
    ($state.List[0].InputMethodTips -join ',') -ne $state.Tip -or $state.List.Count -ne 1 -or
    $lines.Count -ne 20 -or ($lines -match '^ÉCART    (Clavier|Sélecteur|Barre|Langues|Pack)')) {
    throw ($lines -join [Environment]::NewLine)
}
'OK - application simulée'

# All writes are handled by the mocks above.
function Install-Language { throw 'Unexpected reinstallation' }
foreach ($iteration in 1..5) {
    $null = & $worker $fr $true
    if ($state.List.Count -ne 1 -or $state.Tip -ne '040C:0000040C' -or
        ($state.List[0].InputMethodTips -join ',') -ne $state.Tip -or
        $state.Writes.ShowStatus -ne 3 -or !$state.Legacy) {
        throw "Unstable keyboard configuration on iteration $iteration"
    }
}
'OK - repeated simulated configuration'
