# Réponses – Fatima Ezzahra Arfaoui (E55)

## Niveau 0

**1. Quelle méthode sert à obtenir le jeton ? Pourquoi pas GET ?**
POST. On envoie des identifiants pour que le serveur crée un jeton. GET sert à lire une ressource existante sans rien créer.

**2. Dans quel en-tête le jeton est-il envoyé ? Et quand il expire ?**
Dans l'en-tête `X-Auth-Token`. Il expire après environ une heure : le serveur répond alors 401 et il faut demander un nouveau jeton.

**3. Combien d'équipements ? Lesquels sont injoignables ?**
4 équipements (sw1, sw2, sw3, sw4). Aucun n'est injoignable : tous sont `Reachable`.

**4. Quel code renvoie la requête sans jeton ?**
401 Unauthorized : le serveur refuse la requête car elle n'est pas authentifiée.

**5. Signification des codes**
- 200 : requête réussie.
- 201 : ressource créée.
- 204 : réussi, sans contenu dans la réponse.
- 401 : authentification absente ou refusée.
- 404 : ressource introuvable.

**6. Quelle clé contient la liste ? Trois champs ?**
La clé `response`. Exemples : `hostname`, `managementIpAddress`, `softwareVersion`.

**Preuve : une requête décrite partie par partie**
- Méthode : GET
- URL : `{{dnac_url}}/dna/intent/api/v1/network-device`
- En-tête : `X-Auth-Token: <jeton>`
- Code : 200 OK
- Corps : un JSON dont la clé `response` contient les 4 équipements.

## Niveau 1

**1. À quoi sert timeout ?**
Il limite l'attente (15 s ici). Sans lui, le script peut rester bloqué très longtemps si la sandbox ne répond plus.

**2. Que fait raise_for_status() ?**
Elle déclenche une erreur si le code HTTP est 4xx ou 5xx.

**3. Pourquoi mettre les mots de passe dans .env ?**
Pour ne pas les écrire dans le code ni les publier dans Git. On peut les changer sans modifier le script.

**4. Quel risque avec verify=False en production ?**
On ne vérifie plus l'identité du serveur : un attaquant placé au milieu (man-in-the-middle) peut se faire passer pour lui et voler les identifiants ou le jeton.

## Niveau 2

**1. Les trois ressources ont-elles la même structure JSON ? Laquelle est la plus difficile ?**
Non. Les trois ont une clé `response`, mais son contenu diffère. La santé des clients est la plus difficile à lire : les valeurs sont imbriquées (`response`, puis `scoreDetail`, puis `scoreCategory.value`).

**2. Combien de requêtes ? Comment aller plus vite ?**
5 requêtes : le jeton, les équipements, la santé du réseau, la santé des clients et les incidents. Pour aller plus vite toutes les 5 minutes : réutiliser le jeton tant qu'il est valide, garder la connexion ouverte avec `requests.Session()` et lancer les lectures en parallèle.

**3. Par rapport à SNMP, qu'apporte Catalyst Center ?**
Avec SNMP, on interroge les équipements un par un et on interprète des valeurs brutes. Catalyst Center centralise les données, calcule des scores de santé, détecte les incidents avec une priorité et fournit tout en JSON par une seule API.

**Preuve avec le seuil à 100**
Sur la sandbox, le score réel est 100 : il n'est pas inférieur au seuil, donc aucune alerte. Le second rapport utilise les données du plan B (score 75) pour montrer l'alerte.

## Niveau 3

**1. En lançant `creer` deux fois, quels codes HTTP ? Pourquoi différents ?**
201 la première fois : la Loopback est créée. 204 la seconde : elle existe déjà, PUT la remplace par le même contenu, sans corps de réponse.

**2. PUT, PATCH ou POST ?**
PUT crée ou remplace la ressource à une URL précise ; on peut le relancer sans problème. PATCH modifie seulement les champs envoyés. POST crée un nouvel objet sous le parent ; le relancer provoque une erreur de conflit (409).

**3. RESTCONF (JSON) et NETCONF (XML) : même modèle YANG ?**
Oui, `ietf-interfaces` avec `ietf-ip`. Les données sont les mêmes ; seuls le protocole et l'encodage changent.

**4. Que montre `show running-config interface Loopback155` ?**
    interface Loopback155
     description Projet Atlas - etudiant E55
     ip address 10.100.55.1 255.255.255.255
La configuration créée par l'API apparaît dans la CLI comme si elle avait été tapée à la main.

## Niveau 4

**1. En lançant `deployer` deux fois, que se passe-t-il ? Pourquoi est-ce une qualité ?**
Les deux fois, HTTP 200, sans erreur ni doublon : l'APIC compare le modèle à l'existant. C'est l'idempotence : on peut relancer le script sans risque.

**2. Quel EPG fournit le contrat, lequel le consomme ? Et un flux HTTP de web vers db ?**
`db` fournit le contrat `web-vers-db`, `web` le consomme. Un flux HTTP (TCP 80) est bloqué : seul TCP 5432 (PostgreSQL) est autorisé.

**3. Quel lien entre l'interface de l'APIC et le JSON ?**
Chaque objet du JSON apparaît dans l'arbre de l'interface, avec le même nom et la même hiérarchie : tenant Atlas-E55, VRF, bridge domain, profil applicatif, EPG et contrat.

**4. Par rapport au niveau 3, intention ou configuration d'équipements ?**
Ici on décrit une intention : ce que l'application doit avoir, et le contrôleur l'applique au réseau. Au niveau 3, on configurait directement un équipement précis.
