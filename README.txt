================================================================================
                    REDSHIFT CONTROLLER - GUIDE COMPLET
================================================================================

Interface graphique avancée pour contrôler Redshift sous Linux (XFCE/GNOME).
Permet d'ajuster facilement la température de couleur de l'écran pour protéger
vos yeux.

================================================================================
TABLE DES MATIERES
================================================================================

1. Fonctionnalités
2. Prérequis
3. Installation
4. Configuration
5. Démarrage automatique
6. Résolution des conflits
7. Utilisation
8. Structure des fichiers
9. Dépannage
10. Notes et recommandations

================================================================================
1. FONCTIONNALITES
================================================================================

- Interface sombre moderne avec thème personnalisé
- Contrôle en temps réel de la température de couleur (1000K - 10000K)
- Mode automatique (adaptation selon l'heure) et mode manuel
- Réglage de la luminosité (10% - 100%)
- Sauvegarde automatique de la configuration
- Icône dans la barre des tâches avec menu contextuel
- Détection automatique des conflits avec redshift-gtk
- Configuration personnalisable (latitude, longitude, températures jour/nuit)

================================================================================
2. PREREQUIS
================================================================================

Système d'exploitation :
- Linux (testé sur Debian/Ubuntu et dérivés)
- Environnement de bureau XFCE ou GNOME recommandé

Logiciels requis (à installer dans l'ordre) :

  # Redshift (le programme principal)
  sudo apt install redshift

  # Dépendances Python pour l'interface graphique
  sudo apt install python3-pyqt5

  # Optionnel : pour la localisation automatique
  sudo apt install geoclue-2.0

================================================================================
3. INSTALLATION
================================================================================

Étape 1 - Télécharger les fichiers
-----------------------------------
Placez-vous dans le dossier où vous souhaitez installer le programme :

  cd /home/votre_utilisateur/Tools

Téléchargez ou copiez les fichiers suivants :
  - redshift-controller.py (le script principal)
  - redshift-control-gui-icon.png (l'icône personnalisée)

Étape 2 - Rendre le script exécutable
---------------------------------------
  chmod +x redshift-controller.py

Étape 3 - Vérifier l'installation
-----------------------------------
Testez la syntaxe du script :

  python3 -m py_compile redshift-controller.py

Si aucune erreur n'est affichée, l'installation est correcte.

Étape 4 - Tester le programme
-------------------------------
Lancez-le manuellement pour vérifier son fonctionnement :

  ./redshift-controller.py

================================================================================
4. CONFIGURATION
================================================================================

Fichier de configuration
-------------------------
Le programme crée automatiquement un fichier de configuration Redshift ici :

  ~/.config/redshift/redshift.conf

Ce fichier contient :
  - Température de jour (défaut : 6500K)
  - Température de nuit (défaut : 3500K)
  - Latitude (défaut : 48)
  - Longitude (défaut : 2)

Personnaliser la localisation
------------------------------
Pour ajuster automatiquement la température selon votre position :

1. Ouvrez l'interface de Redshift Controller
2. Modifiez les valeurs Latitude et Longitude
3. Cliquez sur "Sauvegarder Configuration"

Pour trouver vos coordonnées :
  - Rendez-vous sur https://www.coordonnees-gps.fr/
  - Entrez votre ville
  - Copiez les valeurs de latitude et longitude

================================================================================
5. DEMARRAGE AUTOMATIQUE
================================================================================

Étape 1 - Créer le dossier autostart (s'il n'existe pas)
---------------------------------------------------------
  mkdir -p ~/.config/autostart

Étape 2 - Créer le fichier .desktop
-------------------------------------
  nano ~/.config/autostart/redshift-controller.desktop

Collez le contenu suivant (adaptez le chemin) :

  [Desktop Entry]
  Type=Application
  Name=Redshift Controller
  Comment=Contrôleur graphique avancé pour Redshift
  Exec=/chemin/complet/vers/redshift-controller.py
  Icon=/chemin/complet/vers/redshift-control-gui-icon.png
  Terminal=false
  Categories=Utility;
  X-GNOME-Autostart-enabled=true
  X-XFCE-Source=file:///home/votre_utilisateur/.config/autostart/redshift-controller.desktop

IMPORTANT : Remplacez /chemin/complet/vers/ par le chemin réel, par exemple :
  Exec=/home/morgan/Tools/redshift-controller.py
  Icon=/home/morgan/Tools/redshift-control-gui-icon.png

Étape 3 - Rendre le fichier exécutable
----------------------------------------
  chmod +x ~/.config/autostart/redshift-controller.desktop

Étape 4 - Vérifier l'activation
---------------------------------
1. Ouvrez Paramètres → Session et démarrage
2. Allez dans l'onglet "Démarrage automatique d'application"
3. Vérifiez que "Redshift Controller" apparaît et est coché

================================================================================
6. RESOLUTION DES CONFLITS
================================================================================

PROBLEME : Redshift-gtk se lance aussi
---------------------------------------
Si redshift-gtk est configuré pour démarrer automatiquement, il entrera en
conflit avec Redshift Controller.

SOLUTION 1 : Via l'interface graphique (Recommandé)
----------------------------------------------------
1. Ouvrez Paramètres → Session et démarrage
2. Onglet "Démarrage automatique d'application"
3. Cherchez "Redshift" ou "redshift-gtk" dans la liste
4. Décochez la case ou supprimez l'entrée

SOLUTION 2 : Via le terminal
------------------------------
Recherchez les fichiers de démarrage automatique :

  ls ~/.config/autostart/ | grep -i redshift

Désactivez le fichier redshift-gtk :

  # Option 1 : Renommer pour désactiver
  mv ~/.config/autostart/redshift-gtk.desktop ~/.config/autostart/redshift-gtk.desktop.bak

  # Option 2 : Supprimer
  rm ~/.config/autostart/redshift-gtk.desktop

SOLUTION 3 : Vérifier les services système
--------------------------------------------
Certains systèmes peuvent avoir un service systemd :

  # Vérifier si un service existe
  systemctl --user list-unit-files | grep redshift

  # Désactiver le service si présent
  systemctl --user disable redshift-gtk.service
  systemctl --user stop redshift-gtk.service

GESTION AUTOMATIQUE DES CONFLITS
---------------------------------
Redshift Controller détecte automatiquement si redshift-gtk est en cours
d'exécution et l'arrête pour éviter les conflits. Vous verrez un message
dans le terminal :

  "redshift-gtk est déjà en cours. Arrêt en cours..."

================================================================================
7. UTILISATION
================================================================================

Lancement manuel
-----------------
  ./redshift-controller.py

Interface principale
---------------------
L'interface comprend 4 sections :

1. CONTROLE PRINCIPAL
   - Case à cocher "Activer Redshift" : démarre/arrête le processus
   - Bouton "Mode: Automatique/Manuel" : bascule entre les modes
   - Affichage de la Température actuelle

2. TEMPERATURE DE COULEUR
   - Slider vertical pour ajuster la température (1000K - 10000K)
   - Affichage en temps réel de la valeur

3. LUMINOSITE
   - Slider horizontal pour ajuster la luminosité (10% - 100%)

4. PARAMETRES AUTOMATIQUES
   - Température de jour/nuit
   - Coordonnées GPS (latitude/longitude)
   - Bouton "Sauvegarder Configuration"

Icône de notification
----------------------
L'icône apparaît dans la barre des tâches (en haut à droite sous XFCE) :

  - Clic gauche  : Ouvre l'interface
  - Clic droit   : Affiche le menu contextuel
      * Afficher l'interface
      * Activer/Désactiver
      * Quitter

Modes de fonctionnement
------------------------

MODE AUTOMATIQUE (Recommandé) :
  - Redshift ajuste automatiquement la température selon l'heure
  - Température chaude la nuit (moins de lumière bleue)
  - Température neutre le jour
  - Basé sur votre localisation

MODE MANUEL :
  - Vous contrôlez la température via le slider
  - Idéal pour des besoins spécifiques
  - Désactive l'ajustement automatique

Sauvegarder la configuration
------------------------------
Après avoir modifié les paramètres :
1. Ajustez les valeurs souhaitées
2. Cliquez sur "Sauvegarder Configuration"
3. Les paramètres sont enregistrés dans ~/.config/redshift/redshift.conf
4. Redshift redémarre automatiquement avec la nouvelle configuration

================================================================================
8. STRUCTURE DES FICHIERS
================================================================================

/home/votre_utilisateur/Tools/
── redshift-controller.py          # Script principal
── redshift-control-gui-icon.png   # Icône personnalisée
└── README.txt                      # Ce fichier

~/.config/
├── autostart/
│   └── redshift-controller.desktop # Démarrage automatique
└── redshift/
    └── redshift.conf               # Configuration Redshift

================================================================================
9. DEPANNAGE
================================================================================

Le programme ne démarre pas
-----------------------------
Vérifiez que Redshift est installé :

  redshift -V

Installez-le si nécessaire :

  sudo apt install redshift

L'interface est toute blanche/noire
------------------------------------
Problème de thème PyQt5. Essayez :

  sudo apt install qt5-style-plugins

La température ne change pas
------------------------------
Vérifiez que Redshift est activé (case cochée) et qu'aucun autre programme
ne le contrôle.

Erreur de permission
---------------------
Assurez-vous que le script est exécutable :

  chmod +x redshift-controller.py

Le service systemd ne fonctionne pas
-------------------------------------
Si vous aviez créé un service systemd précédemment, supprimez-le :

  sudo systemctl stop redshift-controller.service
  sudo systemctl disable redshift-controller.service
  sudo rm /etc/systemd/system/redshift-controller.service
  sudo systemctl daemon-reload

================================================================================
10. NOTES ET RECOMMANDATIONS
================================================================================

Températures recommandées
--------------------------
  - Jour : 5500K - 6500K (lumière naturelle)
  - Nuit : 3000K - 4000K (lumière chaude)

Pourquoi protéger ses yeux
----------------------------
  - La lumière bleue perturbe le cycle du sommeil
  - Réduit la fatigue oculaire
  - Améliore le confort lors de l'utilisation nocturne

Conseils d'utilisation
-----------------------
  - Activez le mode automatique pour un usage quotidien
  - Utilisez le mode manuel pour des sessions de travail spécifiques
  - Ajustez la latitude/longitude pour une meilleure précision
  - N'oubliez pas de sauvegarder après chaque modification

================================================================================
FIN DU DOCUMENT
================================================================================

Licence : GPL-3.0
