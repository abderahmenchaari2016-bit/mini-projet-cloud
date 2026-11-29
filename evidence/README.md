# Preuves de vérification

Les fichiers texte et JSON de ce dossier ont été produits par les commandes Docker et les réponses HTTP réelles du prototype le 20 novembre 2026, avant l'ajout de PostgreSQL. Ils documentent l'état antérieur et ne prouvent pas le déploiement PostgreSQL actuel.

- `hello-world.txt` : sortie de l'image officielle `hello-world`.
- `docker-ps.txt` et `docker-compose-ps.txt` : état réel des conteneurs au moment du contrôle.
- `docker-compose-build.txt` et `docker-compose-up.txt` : reconstruction des images et démarrage avec Compose.
- `smoke-test.txt` : résultat lisible des contrôles de santé, de création de commande et de communication inter-services.
- `demo-results.json` : réponses JSON obtenues auprès des services pendant le même parcours.

## Captures d'écran

Le sous-dossier `screenshots/` contient les images fournies pour la remise. Elles datent d'avant l'ajout de PostgreSQL; reprendre Docker Desktop et `docker compose ps` après le prochain démarrage afin de montrer la base et les trois APIs ensemble :

- `01-docker-images.png` : images des trois services et hello-world dans Docker Desktop.
- `02-docker-desktop-containers-stopped.png` : groupe du projet présent, mais arrêté au moment de cette capture.
- `03-hello-world.png` : exécution réussie de hello-world.
- `04-compose-build.png` : build des trois images Compose.
- `05-compose-ps-healthy.png` : les trois services en état healthy.
- `06-github-repository-public.png` : dépôt GitHub public.

Le parcours applicatif et l'événement inter-services sont également documentés par `smoke-test.txt` et `demo-results.json`. La capture d'une réponse API dans le navigateur peut être ajoutée séparément si elle est exigée.
