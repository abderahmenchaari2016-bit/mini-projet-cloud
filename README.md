# Prototype cloud pour une boutique artisanale

Ce dépôt conserve une petite API Flask autonome pour la partie 3 du sujet et ajoute un prototype microservices pour la partie 4. Le prototype utilise trois services REST indépendants : catalogue, commandes et notifications, avec PostgreSQL pour leur persistance.

## Livrables du mini-projet

- Rapport de recommandation stratégique et technique : [PDF](output/pdf/rapport-recommandation-cloud.pdf), source de travail [Markdown](docs/rapport_cloud.md).
- Régénérer le PDF après modification du rapport : `python scripts/build_report_pdf.py` (dépendance : `pip install -r requirements-report.txt`).
- Schéma de l'architecture réellement déployée : [SVG](docs/architecture-prototype.svg).
- Démonstration de bout en bout : `python scripts/smoke_test.py`.
- PostgreSQL conteneurisé, avec un schéma séparé par microservice et un volume persistant.
- Compose avancé : variables d'environnement, réseau privé personnalisé et contrôles de santé.
- Déroulé de soutenance de six minutes : [script](docs/demo-script.md).
- CI GitHub Actions : construit les images et teste le parcours catalogue, commande et notification sur chaque push et pull request.

## Équipe

Chaari Mohamed Abderrahmen, Mzid Rayen, Louhichi Anas et Guidara Anis.

## Dépôt GitHub

[https://github.com/abderahmenchaari2016-bit/mini-projet-cloud](https://github.com/abderahmenchaari2016-bit/mini-projet-cloud)

Les preuves texte et les captures fournies se trouvent sous `evidence/`. Les captures actuelles ont été réalisées avant l'ajout de PostgreSQL; reprendre une capture Docker Desktop et un `docker compose ps` après le prochain démarrage afin de montrer la base et les trois APIs ensemble. La capture d'une réponse API dans le navigateur reste à ajouter si elle est demandée.

## Architecture actuelle

| Service | Port local | Responsabilité | Persistance |
| --- | ---: | --- | --- |
| Catalogue | 8001 | Lister, rechercher, consulter et ajouter des produits | Schéma PostgreSQL `catalog` |
| Commandes | 8002 | Créer et consulter les commandes | Schéma PostgreSQL `orders` |
| Notifications | 8003 | Enregistrer les événements de notification | Schéma PostgreSQL `notifications` |

Les conteneurs communiquent sur le réseau Docker `cloud-network`. PostgreSQL est persisté dans le volume `postgres_data` et n'expose pas son port à l'hôte. Chaque microservice utilise un schéma distinct de cette base. Lorsqu'une commande est créée, le service commandes vérifie le produit auprès du catalogue, enregistre la commande, puis transmet un événement au service notifications. Ce dernier conserve l'événement pour la démonstration ; il n'envoie pas encore de véritable e-mail.

Chaque service possède son propre code, son Dockerfile et son schéma PostgreSQL. Le volume Docker conserve les données quand les conteneurs sont arrêtés. La configuration locale peut être personnalisée dans un fichier `.env` copié depuis `.env.example`; les valeurs par défaut sont réservées à la démonstration locale.

## Schéma d'architecture

~~~mermaid
flowchart LR
    client[Client REST]

    subgraph docker[Docker Compose - cloud-network]
        catalog[Catalogue API :8001]
        orders[Commandes API :8002]
        notifications[Notifications API :8003]
        db[(PostgreSQL - volume postgres_data)]

        catalog -->|schema catalog| db
        orders -->|schema orders| db
        notifications -->|schema notifications| db
        orders -->|GET product| catalog
        orders -->|POST notification event| notifications
    end

    client -->|REST :8001| catalog
    client -->|REST :8002| orders
    client -->|REST :8003| notifications
~~~

## Démarrer les microservices

Dans un terminal ouvert à la racine du projet :

    docker compose up --build -d
    docker compose ps

Compose démarre PostgreSQL, attend son contrôle de santé, puis lance les trois APIs. Pour personnaliser les identifiants de démonstration, exécuter `Copy-Item .env.example .env` dans PowerShell, modifier les valeurs, puis démarrer Compose.

Les services sont accessibles sur http://localhost:8001, http://localhost:8002 et http://localhost:8003.

Vérifier le parcours complet (santé, catalogue, commande, notification) :

    python scripts/smoke_test.py

Le workflow `.github/workflows/ci.yml` lance le même parcours avec Docker Compose sur GitHub Actions.

Pour suivre les journaux :

    docker compose logs -f

Pour arrêter les conteneurs en conservant les bases :

    docker compose down

## Parcours de démonstration

Afficher les produits du catalogue :

    curl http://localhost:8001/products

Créer une commande. L'identifiant produit 1 correspond au savon déjà présent dans le catalogue :

    curl -X POST http://localhost:8002/orders \
      -H 'Content-Type: application/json' \
      -d '{"customer_name":"Client démo","customer_email":"demo@example.com","product_id":1,"quantity":2}'

Consulter les commandes et l'événement créé par la commande :

    curl http://localhost:8002/orders
    curl http://localhost:8003/notifications

Vérifier la disponibilité de chaque service :

    curl http://localhost:8001/health
    curl http://localhost:8002/health
    curl http://localhost:8003/health

## Routes REST

### Catalogue

| Méthode | Route | Usage |
| --- | --- | --- |
| GET | /health | Vérifier le service et sa base |
| GET | /products | Lister les produits |
| GET | /products?q=savon | Rechercher par nom ou catégorie |
| GET | /products/{id} | Consulter un produit |
| POST | /products | Ajouter un produit |

Exemple de corps pour POST /products :

    {
      "name": "Crème naturelle",
      "category": "Soins naturels",
      "description": "Crème artisanale.",
      "price_tnd": "25.000"
    }

### Commandes

| Méthode | Route | Usage |
| --- | --- | --- |
| GET | /health | Vérifier le service et sa base |
| GET | /orders | Lister les commandes |
| GET | /orders/{id} | Consulter une commande |
| POST | /orders | Vérifier le produit, enregistrer la commande et demander une notification |

Exemple de corps pour POST /orders :

    {
      "customer_name": "Client démo",
      "customer_email": "demo@example.com",
      "product_id": 1,
      "quantity": 2
    }

### Notifications

| Méthode | Route | Usage |
| --- | --- | --- |
| GET | /health | Vérifier le service et sa base |
| POST | /notify | Enregistrer un événement de notification |
| GET | /notifications | Lister les événements |
| GET | /notifications?order_id=1 | Filtrer par commande |
| GET | /notifications/{id} | Consulter un événement |

## API Flask autonome de la partie 3

Les fichiers app.py, requirements.txt et Dockerfile à la racine restent disponibles pour la première API du projet :

    docker build -t cosmetics-api .
    docker run --rm -p 8000:8000 cosmetics-api

Puis ouvrir http://localhost:8000/ ou http://localhost:8000/products.

## Limites du prototype

- Les notifications sont enregistrées mais aucun e-mail n'est envoyé.
- L'API ne gère pas encore l'authentification, le paiement ni le stock.
- PostgreSQL en conteneur convient à la démonstration locale ; un DBaaS avec sauvegardes gérées pourra être utilisé en production.
- Le prototype n'est pas destiné à être exposé directement sur Internet.
