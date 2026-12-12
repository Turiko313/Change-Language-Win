# Windows Settings Changer

Application portable pour Windows 11 64 bits avec les commandes de gestion des langues. Aucun Python, pip ou module tiers à installer.

## Utilisation

1. Extrayez le dépôt et ouvrez **WindowsSettingsChanger.bat**. Pour obtenir un fichier portable unique, lancez **build.bat** une fois puis copiez uniquement **Windows Settings Changer.exe**. La compilation utilise le compilateur .NET Framework de Windows.
2. Acceptez la demande administrateur avec le compte à configurer. Si vous fournissez les identifiants d’un autre compte, les réglages personnels viseront cet autre compte.
3. Consultez le diagnostic automatique. **Vérifier** relit les paramètres sans les modifier. **Rétablir le profil France** réinitialise les choix dans la fenêtre.
4. Cliquez sur **Appliquer et vérifier**, puis confirmez. Redémarrez et relancez le diagnostic pour contrôler la session active.

## Profil France

Par défaut, le programme choisit le français de France pour l’affichage du compte et du système, les formats et la langue des programmes non Unicode. Il règle le pays sur France, le fuseau sur Paris, le premier jour sur lundi et les heures sur 24 h.

**La liste des langues et des claviers du compte est remplacée par une seule langue et un seul clavier** (AZERTY français par défaut). Vérifiez la saisie de votre mot de passe avant de confirmer. Les packs déjà installés restent disponibles. Le programme active la barre de langue classique puis la masque. Le diagnostic contrôle ces réglages, sans inspecter visuellement la barre des tâches.

Le thème reste inchangé par défaut. La copie des paramètres internationaux vers l’écran de connexion et les futurs comptes est facultative. Le redémarrage ou l’arrêt demande une confirmation supplémentaire.

## Limites

- Si le pack manque, Windows Update doit pouvoir le télécharger. Les fonctions facultatives sont proposées lors de cette installation. La disponibilité des langues dépend de l’édition de Windows et des stratégies de l’organisation.
- Les contrôles comparent la configuration au profil sélectionné. Ils ne couvrent pas les traductions des applications tierces, les futurs comptes ni les paramètres propres aux autres utilisateurs.
- Une erreur interrompt le traitement sans annuler les modifications déjà effectuées. Vérifiez à nouveau les paramètres avant de réessayer.

## Vérification sans modification

Dans Windows PowerShell, depuis le dossier du projet, exécutez les commandes suivantes séparément.

~~~powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Settings.ps1 -Audit
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Settings.ps1 -Smoke
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\Tests.ps1
~~~

Le premier contrôle affiche les écarts. Le deuxième construit la fenêtre et teste le diagnostic en arrière-plan. Le troisième simule les écritures du profil France. Le fichier compilé accepte aussi l’argument --test pour tester la fenêtre sans l’afficher.
