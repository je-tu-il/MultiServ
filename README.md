# 🖥️ MultiServ — Déploiement & Flasher Automatisé Serveur Debian

Script d'écriture et de déploiement automatisé sur disque USB/serveur pour Debian headless avec configuration Cloud-Init (cidata).

## 📁 Structure

- **FLASH_SERVEUR.bat** : Lanceur d'administration automatique (demande UAC et exécute Python).
- **lash_to_disk.py** : Moteur Python d'injection et de préparation des partitions disque.
- **cidata/** : Fichiers Cloud-Init automatisés :
  - user-data : Provisioning des utilisateurs, clés SSH et packages de démarrage.
  - meta-data : Identifiant de l'instance et hostname.

## 🚀 Utilisation

Double-cliquez sur FLASH_SERVEUR.bat avec les droits Administrateur pour flasher le disque cible.
