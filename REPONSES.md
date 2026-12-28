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
