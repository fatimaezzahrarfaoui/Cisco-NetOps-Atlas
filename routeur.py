"""Niveau 3 : configurer la Loopback de l'étudiant en RESTCONF et NETCONF."""
import sys
from xml.dom import minidom

import requests

from commun import (DELAI, ETUDIANT, PLAN_B, VERIFIER_TLS, executer,
                    numero_etudiant, param, planb)

ENTETES = {"Accept": "application/yang-data+json",
           "Content-Type": "application/yang-data+json"}


def nom_loopback():
    return f"Loopback{100 + numero_etudiant()}"


def adresse_loopback():
    return f"10.100.{numero_etudiant()}.1"


def restconf(methode, chemin, corps=None):
    """Envoie une requête RESTCONF au routeur."""
    url = (f"https://{param('XE_HOST')}:{param('XE_RESTCONF_PORT', '443')}"
           f"/restconf/data/{chemin}")
    return requests.request(methode, url, json=corps, headers=ENTETES,
                            auth=(param("XE_USER"), param("XE_PASSWORD")),
                            verify=VERIFIER_TLS, timeout=DELAI)


def obtenir(chemin, fichier_planb):
    if PLAN_B:
        return planb(fichier_planb)
    r = restconf("GET", chemin)
    r.raise_for_status()
    return r.json()


def interfaces():
    donnees = obtenir("ietf-interfaces:interfaces", "restconf_interfaces.json")
    return donnees["ietf-interfaces:interfaces"]["interface"]


def adresse(interface):
    """Renvoie (ip, masque), ou des tirets sans adresse."""
    liste = interface.get("ietf-ip:ipv4", {}).get("address", [])
    return (liste[0]["ip"], liste[0]["netmask"]) if liste else ("-", "-")


def lire():
    nom = obtenir("Cisco-IOS-XE-native:native/hostname",
                  "restconf_hostname.json")["Cisco-IOS-XE-native:hostname"]
    print(f"Routeur : {nom}")
    ligne = "{:<20}{:<32}{:<8}{}"
    print(ligne.format("Interface", "Adresse", "Active", "Description"))
    for i in interfaces():
        print(ligne.format(i["name"], "/".join(adresse(i)),
                           str(i.get("enabled")), i.get("description", "")))


def creer():
    nom = nom_loopback()
    corps = {"ietf-interfaces:interface": {
        "name": nom,
        "description": f"Projet Atlas - etudiant {ETUDIANT}",
        "type": "iana-if-type:softwareLoopback",
        "enabled": True,
        "ietf-ip:ipv4": {"address": [
            {"ip": adresse_loopback(), "netmask": "255.255.255.255"}]},
    }}
    if PLAN_B:
        print(f"{nom} : création simulée (plan B)")
        return
    r = restconf("PUT", f"ietf-interfaces:interfaces/interface={nom}", corps)
    r.raise_for_status()
    etat = "créée" if r.status_code == 201 else "déjà là, mise à jour"
    print(f"{nom} : {etat} (HTTP {r.status_code})")


def verifier():
    nom = nom_loopback()
    for i in interfaces():
        if i["name"] == nom and adresse(i)[0] == adresse_loopback():
            print(f"Vérification : {nom} {'/'.join(adresse(i))} "
                  f"« {i.get('description', '')} »")
            return True
    print(f"Vérification : {nom} absente ou adresse incorrecte")
    return False


def netconf():
    nom = nom_loopback()
    if PLAN_B:
        xml = planb("netconf_loopback.xml")
    else:
        from ncclient import manager

        filtre = (
            '<interfaces xmlns="urn:ietf:params:xml:ns:yang:ietf-interfaces">'
            f"<interface><name>{nom}</name></interface></interfaces>")
        try:
            with manager.connect(
                    host=param("XE_HOST"),
                    port=int(param("XE_NETCONF_PORT", "830")),
                    username=param("XE_USER"),
                    password=param("XE_PASSWORD"),
                    hostkey_verify=False, look_for_keys=False,
                    allow_agent=False, timeout=DELAI,
                    device_params={"name": "iosxe"}) as m:
                xml = m.get_config(source="running",
                                   filter=("subtree", filtre)).xml
        except Exception as e:  # erreurs SSH / NETCONF
            raise SystemExit(f"NETCONF impossible ({type(e).__name__}) : {e}")
    joli = minidom.parseString(xml.encode()).toprettyxml(indent="  ")
    print("\n".join(l for l in joli.splitlines() if l.strip()))


def supprimer():
    nom = nom_loopback()
    if PLAN_B:
        print(f"{nom} : suppression simulée (plan B)")
        return
    r = restconf("DELETE", f"ietf-interfaces:interfaces/interface={nom}")
    if r.status_code == 404:
        print(f"{nom} : déjà absente (HTTP 404)")
        return
    r.raise_for_status()
    print(f"{nom} : supprimée (HTTP {r.status_code})")


ACTIONS = {"lire": lire, "creer": creer, "verifier": verifier,
           "netconf": netconf, "supprimer": supprimer}


def main():
    demandes = sys.argv[1:] or ["lire", "creer", "verifier", "netconf"]
    for action in demandes:
        if action not in ACTIONS:
            raise SystemExit("Actions possibles : " + ", ".join(ACTIONS))
        ACTIONS[action]()


if __name__ == "__main__":
    executer(main)
