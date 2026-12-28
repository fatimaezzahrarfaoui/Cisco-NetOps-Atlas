"""Niveau 1 : inventaire des équipements du campus."""
import csv

import requests

from commun import DELAI, PLAN_B, VERIFIER_TLS, executer, param, planb


def jeton():
    """Demande un jeton d'authentification à Catalyst Center."""
    if PLAN_B:
        return planb("dnac_token.json")["Token"]
    r = requests.post(f"{param('DNAC_URL')}/dna/system/api/v1/auth/token",
                      auth=(param("DNAC_USER"), param("DNAC_PASSWORD")),
                      verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    return r.json()["Token"]


def lire(chemin, token, fichier_planb):
    """GET avec le jeton ; renvoie le contenu de "response"."""
    if PLAN_B:
        return planb(fichier_planb)["response"]
    r = requests.get(f"{param('DNAC_URL')}{chemin}",
                     headers={"X-Auth-Token": token},
                     verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    return r.json()["response"]


def equipements(token):
    return lire("/dna/intent/api/v1/network-device", token,
                "dnac_network_device.json")


def main():
    liste = equipements(jeton())

    # Tableau à l'écran
    ligne = "{:<16}{:<17}{:<16}{:<14}{}"
    print(ligne.format("Nom", "Adresse IP", "Modèle", "Version", "État"))
    cles = ["hostname", "managementIpAddress", "platformId",
            "softwareVersion", "reachabilityStatus"]
    lignes = [[str(e.get(c) or "-") for c in cles] for e in liste]
    for valeurs in lignes:
        print(ligne.format(*valeurs))

    # Fichier pour Excel, séparateur ;
    with open("inventaire.csv", "w", newline="", encoding="utf-8-sig") as f:
        ecrivain = csv.writer(f, delimiter=";")
        ecrivain.writerow(["Nom", "Adresse IP", "Modèle", "Version", "État"])
        ecrivain.writerows(lignes)

    print(f"{len(liste)} équipements · fichier : inventaire.csv")


if __name__ == "__main__":
    executer(main)  # traduit les erreurs en messages clairs
