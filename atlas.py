"""Niveau 5 : un seul outil pour les niveaux 1 à 4."""
import argparse
import io
from contextlib import redirect_stdout

import datacenter
import inventaire
import routeur
import sante
from commun import ETUDIANT, PLAN_B, executer


def silencieux(fonction, *args):
    """Exécute une fonction sans afficher son texte, renvoie son résultat."""
    with redirect_stdout(io.StringIO()):
        return fonction(*args)


def loopback_presente():
    nom = routeur.nom_loopback()
    if PLAN_B:
        return any(i["name"] == nom for i in routeur.interfaces())
    r = routeur.restconf("GET", f"ietf-interfaces:interfaces/interface={nom}")
    if r.status_code == 404:
        return False
    r.raise_for_status()
    return True


def tenant_present(session):
    return datacenter.TENANT in datacenter.lister_tenants(session)


def deployer():
    print(f"Déploiement de l'application de l'étudiant {ETUDIANT}")
    existait = loopback_presente()
    silencieux(routeur.creer)
    print(f"1/3 Routeur : {routeur.nom_loopback()} "
          f"{'déjà là' if existait else 'créée'}")

    s = datacenter.connexion()
    existait = tenant_present(s)
    silencieux(datacenter.deployer, s)
    print(f"2/3 Datacenter : {datacenter.TENANT} "
          f"{'déjà là' if existait else 'créé'}")

    routeur_ok = silencieux(routeur.verifier)
    objets = silencieux(datacenter.verifier, s)
    etat_final = "conforme" if routeur_ok and objets == 5 else "NON conforme"
    print(f"3/3 Vérification : {etat_final} ({objets} objets ACI relus)")


def etat():
    print(f"Routeur : {routeur.nom_loopback()} "
          f"{'présente' if loopback_presente() else 'absente'}")
    s = datacenter.connexion()
    print(f"Datacenter : {datacenter.TENANT} "
          f"{'présent' if tenant_present(s) else 'absent'}")


def nettoyer():
    nom = routeur.nom_loopback()
    if loopback_presente():
        silencieux(routeur.supprimer)
        print(f"Routeur : {nom} supprimée")
    else:
        print(f"Routeur : {nom} déjà absente")

    s = datacenter.connexion()
    if tenant_present(s):
        silencieux(datacenter.supprimer, s)
        print(f"Datacenter : {datacenter.TENANT} supprimé")
    else:
        print(f"Datacenter : {datacenter.TENANT} déjà absent")


COMMANDES = {
    "inventaire": (inventaire.main, "inventaire du campus et fichier CSV"),
    "sante": (sante.main, "rapport de santé du campus avec alertes"),
    "deployer": (deployer, "crée la Loopback et le tenant, puis vérifie"),
    "etat": (etat, "indique si la Loopback et le tenant existent"),
    "nettoyer": (nettoyer, "supprime la Loopback et le tenant"),
}


def main():
    parseur = argparse.ArgumentParser(
        description="Outil NetOps d'Atlas Distribution")
    commandes = parseur.add_subparsers(dest="commande", required=True)
    for nom, (_, aide) in COMMANDES.items():
        commandes.add_parser(nom, help=aide, description=aide)
    choix = parseur.parse_args().commande
    executer(COMMANDES[choix][0])


if __name__ == "__main__":
    main()
