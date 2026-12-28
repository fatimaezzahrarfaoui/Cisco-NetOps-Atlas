"""Niveau 4 : créer le tenant ACI de l'étudiant avec l'API de l'APIC."""
import sys

import requests

from commun import (DELAI, ETUDIANT, PLAN_B, VERIFIER_TLS, executer,
                    numero_etudiant, param, planb)

TENANT = f"Atlas-{ETUDIANT}"


def url(chemin):
    return f"{param('APIC_URL')}{chemin}"


def connexion():
    """Ouvre une session ; elle garde le cookie APIC-cookie."""
    s = requests.Session()
    if not PLAN_B:
        corps = {"aaaUser": {"attributes": {
            "name": param("APIC_USER"), "pwd": param("APIC_PASSWORD")}}}
        r = s.post(url("/api/aaaLogin.json"), json=corps,
                   verify=VERIFIER_TLS, timeout=DELAI)
        r.raise_for_status()
    return s


def obtenir(s, chemin, fichier_planb):
    if PLAN_B:
        return planb(fichier_planb)["imdata"]
    r = s.get(url(chemin), verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    return r.json()["imdata"]


def lister_tenants(s):
    donnees = obtenir(s, "/api/class/fvTenant.json", "aci_tenants.json")
    return [t["fvTenant"]["attributes"]["name"] for t in donnees]


def objet(classe, enfants=None, **attributs):
    """Construit un objet ACI : {classe: {attributes, children}}."""
    contenu = {"attributes": attributs}
    if enfants:
        contenu["children"] = enfants
    return {classe: contenu}


def modele_tenant():
    """Le tenant complet, avec tous ses objets enfants."""
    sous_reseau = f"10.{100 + numero_etudiant()}.1.1/24"
    vrf = objet("fvCtx", name="vrf-prod")
    bd = objet("fvBD", name="bd-boutique", enfants=[
        objet("fvRsCtx", tnFvCtxName="vrf-prod"),
        objet("fvSubnet", ip=sous_reseau)])
    filtre = objet("vzFilter", name="postgresql", enfants=[
        objet("vzEntry", name="tcp-5432", etherT="ip", prot="tcp",
              dFromPort="5432", dToPort="5432")])
    contrat = objet("vzBrCP", name="web-vers-db", enfants=[
        objet("vzSubj", name="sql", enfants=[
            objet("vzRsSubjFiltAtt", tnVzFilterName="postgresql")])])
    # web consomme le contrat, db le fournit
    web = objet("fvAEPg", name="web", enfants=[
        objet("fvRsBd", tnFvBDName="bd-boutique"),
        objet("fvRsCons", tnVzBrCPName="web-vers-db")])
    db = objet("fvAEPg", name="db", enfants=[
        objet("fvRsBd", tnFvBDName="bd-boutique"),
        objet("fvRsProv", tnVzBrCPName="web-vers-db")])
    profil = objet("fvAp", name="boutique", enfants=[web, db])
    return objet("fvTenant", name=TENANT,
                 descr=f"Projet NetOps, etudiant {ETUDIANT}",
                 enfants=[vrf, bd, filtre, contrat, profil])


def lister(s):
    noms = lister_tenants(s)
    print(f"{len(noms)} tenants sur l'APIC : {', '.join(noms)}")


def deployer(s):
    if PLAN_B:
        print(f"{TENANT} : déploiement simulé (plan B)")
        return
    r = s.post(url("/api/mo/uni.json"), json=modele_tenant(),
               verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    print(f"{TENANT} : déployé (HTTP {r.status_code})")


def verifier(s):
    chemin = (f"/api/mo/uni/tn-{TENANT}.json?query-target=subtree"
              "&target-subtree-class=fvCtx,fvBD,fvAEPg,vzBrCP")
    donnees = obtenir(s, chemin, "aci_tenant_contenu.json")
    libelles = {"fvCtx": "VRF", "fvBD": "Bridge domain",
                "fvAEPg": "EPG", "vzBrCP": "Contrat"}
    for element in donnees:
        for classe, contenu in element.items():
            print(f"  {libelles.get(classe, classe)} "
                  f"{contenu['attributes']['name']}")
    if not donnees:
        print(f"{TENANT} : absent")
    return len(donnees)


def supprimer(s):
    if PLAN_B:
        print(f"{TENANT} : suppression simulée (plan B)")
        return
    r = s.delete(url(f"/api/mo/uni/tn-{TENANT}.json"),
                 verify=VERIFIER_TLS, timeout=DELAI)
    r.raise_for_status()
    print(f"{TENANT} : supprimé (HTTP {r.status_code})")


ACTIONS = {"lister": lister, "deployer": deployer,
           "verifier": verifier, "supprimer": supprimer}


def main():
    demandes = sys.argv[1:] or ["lister", "deployer", "verifier"]
    if any(a not in ACTIONS for a in demandes):
        raise SystemExit("Actions possibles : " + ", ".join(ACTIONS))
    s = connexion()
    for action in demandes:
        ACTIONS[action](s)


if __name__ == "__main__":
    executer(main)
