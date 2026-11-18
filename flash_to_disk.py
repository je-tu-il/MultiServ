import os
import sys
import time
import subprocess

TARGET_DISK_NUM = 1
RAW_IMAGE = r"E:\Reste\disk.raw"

def is_admin():
    import ctypes
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def main():
    print("=" * 60)
    print("  PREPARATION DU SERVEUR DEBIAN SUR LE DISQUE 128 GO")
    print("=" * 60)
    
    if not is_admin():
        print("\n[ERREUR] Ce script doit etre execute en tant qu'Administrateur pour ecrire sur le disque physique.")
        print("Relancez le script avec 'Executer en tant qu'administrateur'.")
        input("\nAppuyez sur Entree pour quitter...")
        sys.exit(1)

    if not os.path.exists(RAW_IMAGE):
        print(f"\n[ERREUR] Image introuvable : {RAW_IMAGE}")
        input("\nAppuyez sur Entree pour quitter...")
        sys.exit(1)

    raw_size = os.path.getsize(RAW_IMAGE)
    print(f"Image source : {RAW_IMAGE} ({raw_size / (1024*1024):.1f} Mo)")

    # Verification de securite du disque cible
    cmd = f'powershell -NoProfile -Command "(Get-Disk -Number {TARGET_DISK_NUM}).FriendlyName, (Get-Disk -Number {TARGET_DISK_NUM}).Size, (Get-Disk -Number {TARGET_DISK_NUM}).BusType"'
    res = subprocess.run(cmd, capture_output=True, text=True, shell=True)
    lines = [l.strip() for l in res.stdout.strip().split('\n') if l.strip()]
    
    if len(lines) < 3:
        print("\n[ERREUR] Impossible de detecter le Disque 1.")
        input("\nAppuyez sur Entree pour quitter...")
        sys.exit(1)
        
    name, size_str, bus = lines[0], lines[1], lines[2]
    size_gb = int(size_str) / (1024**3)
    
    print(f"\nDisque cible detecte :")
    print(f"  - Numero : Disque {TARGET_DISK_NUM}")
    print(f"  - Modele : {name}")
    print(f"  - Bus    : {bus}")
    print(f"  - Taille : {size_gb:.1f} Go")

    if "USB" not in bus.upper() and size_gb > 200:
        print("\n[SECURITE] Le disque 1 ne semble pas etre le disque USB de 128 Go ! Annulation.")
        input("\nAppuyez sur Entree pour quitter...")
        sys.exit(1)

    print("\n" + "!" * 60)
    print("ATTENTION : Toutes les donnees du Disque 1 seront effacees !")
    print("!" * 60)
    ans = input("\nVoulez-vous lancer le flashage maintenant ? (O/N) : ").strip().upper()
    if ans not in ['O', 'OUI', 'Y', 'YES']:
        print("Annulation.")
        time.sleep(2)
        sys.exit(0)

    # Nettoyage et verrouillage du disque via diskpart
    print("\nNettoyage de la table de partition du disque cible...")
    dp_script = f"select disk {TARGET_DISK_NUM}\nclean\nrescan\n"
    subprocess.run(["diskpart"], input=dp_script, text=True, capture_output=True)
    time.sleep(1)

    # Ecriture brute sur le disque
    drive_path = f"\\\\.\\PhysicalDrive{TARGET_DISK_NUM}"
    print(f"\nEcriture de Debian Server sur {drive_path}...")
    chunk_size = 4 * 1024 * 1024 # 4 Mo
    written = 0
    t0 = time.time()

    try:
        with open(RAW_IMAGE, 'rb') as f_in, open(drive_path, 'wb') as f_out:
            while True:
                chunk = f_in.read(chunk_size)
                if not chunk:
                    break
                f_out.write(chunk)
                written += len(chunk)
                pct = (written / raw_size) * 100
                elapsed = max(time.time() - t0, 0.001)
                speed_mb = (written / (1024*1024)) / elapsed
                print(f"\r  Progression : {pct:5.1f}% [{written//(1024*1024)}/{raw_size//(1024*1024)} Mo] - {speed_mb:.1f} Mo/s", end="", flush=True)
            f_out.flush()
    except Exception as e:
        print(f"\n\n[ERREUR pendant l'ecriture] : {e}")
        input("\nAppuyez sur Entree pour fermer...")
        sys.exit(1)

    print("\n\nEcriture terminee avec succes !")
    print("\nActualisation des partitions...")
    subprocess.run(["diskpart"], input=f"select disk {TARGET_DISK_NUM}\nrescan\n", text=True, capture_output=True)

    print("\n" + "=" * 60)
    print("  DISQUE DEBIAN SERVEUR PRET !")
    print("=" * 60)
    print("1. Vous pouvez maintenant debrancher le disque et l'installer dans votre PC serveur.")
    print("2. Demarrez le PC : Debian va booter directement.")
    print("3. Cloud-init configure automatiquement l'utilisateur 'debian' et la cle SSH.")
    print("4. Connexion SSH depuis ce PC :")
    print("     ssh -i C:\\Users\\JulesR\\.ssh\\id_ed25519_server debian@debian-server.local")
    print("=" * 60)
    input("\nAppuyez sur Entree pour quitter...")

if __name__ == "__main__":
    main()
