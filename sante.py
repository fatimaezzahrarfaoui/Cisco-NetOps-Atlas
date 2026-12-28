"""Niveau 2 : rapport de santé du campus, avec alertes."""
import os
from datetime import datetime

from commun import executer
from inventaire import equipements, jeton, lire

# Seuil d'alerte (80 par défaut ; SEUIL=100 pour la preuve demandée)
SEUIL_SANTE = int(os.getenv("SEUIL", "80"))


def main():
    token = jeton()
    liste = equipements(token)
    reseau = lire("/dna/intent/api/v1/network-health", token,
                  "dnac_network_health.json")
    clients = lire("/dna/intent/api/v1/client-health", token,
                   "dnac_client_health.json")
    incidents = lire("/dna/intent/api/v1/issues", token, "dnac_issues.json")

    sante = reseau[0] if reseau else {}
    score = sante.get("healthScore")
    injoignables = [e["hostname"] for e in liste
                    if e.get("reachabilityStatus") != "Reachable"]
    # Incidents actifs, triés de P1 à P4
    ouverts = sorted(
        (i for i in incidents if str(i.get("status")).lower() == "active"),
        key=lambda i: str(i.get("priority")))
    graves = [i for i in ouverts if i.get("priority") in ("P1", "P2")]

    # 1. Alertes
    alertes = []
    if score is None:
        alertes.append("Score de santé du réseau non disponible")
    elif score < SEUIL_SANTE:
        alertes.append(f"Santé du réseau à {score}, sous le seuil de {SEUIL_SANTE}")
    if injoignables:
        alertes.append("Équipements injoignables : " + ", ".join(injoignables))
    if graves:
        alertes.append(f"{len(graves)} incident(s) actif(s) de priorité P1 ou P2")

    maintenant = datetime.now().strftime("%d/%m/%Y %H:%M")
    r = [f"# État du campus Atlas · {maintenant}", "", "## Alertes"]
    r += [f"- {a}" for a in alertes] or ["- Aucune alerte"]

    # 2. Équipements
    r += ["", "## Équipements",
          f"- Score global : {score}",
          f"- En bonne santé : {sante.get('goodCount', '-')}",
          f"- En mauvaise santé : {sante.get('badCount', '-')}"]
    r += [f"- {e.get('hostname')} : {e.get('reachabilityStatus')}" for e in liste]

    # 3. Clients (-1 signifie aucun client)
    r += ["", "## Clients"]
    noms = {"ALL": "Tous", "WIRED": "Filaires", "WIRELESS": "Sans fil"}
    for site in clients:
        for d in site.get("scoreDetail", []):
            type_client = d["scoreCategory"]["value"]
            if type_client in noms:
                note = d.get("scoreValue", -1)
                texte = "aucun client" if note == -1 else f"score {note}"
                r.append(f"- {noms[type_client]} : "
                         f"{d.get('clientCount', 0)} client(s), {texte}")

    # 4. Incidents
    r += ["", "## Incidents ouverts"]
    r += [f"- {i.get('priority')} : {i.get('name')}" for i in ouverts] \
        or ["- Aucun incident ouvert"]

    texte = "\n".join(r) + "\n"
    with open("rapport_sante.md", "w", encoding="utf-8") as f:
        f.write(texte)
    print(texte)


if __name__ == "__main__":
    executer(main)
