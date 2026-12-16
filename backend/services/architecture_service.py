
import re
from typing import Any

from backend.services.classifier_service import classify_requirement


class ArchitectureService:
    """Moteur personnalisé d'analyse et de recommandation architecturale."""

    ARCHITECTURES = {
        "layered_monolith": {
            "name": "Architecture monolithique en couches",
            "description": (
                "Une application centralisée organisée en couches "
                "présentation, métier et accès aux données."
            ),
            "components": [
                "Interface utilisateur",
                "API / Contrôleurs",
                "Couche Services",
                "Couche Repository",
                "Base de données"
            ],
            "advantages": [
                "Développement et déploiement simples",
                "Maintenance centralisée",
                "Adaptée aux projets de petite et moyenne taille"
            ],
            "limitations": [
                "Mise à l'échelle indépendante difficile",
                "Couplage possible entre les modules"
            ]
        },
        "microservices": {
            "name": "Architecture Microservices",
            "description": (
                "Une application décomposée en services autonomes "
                "communiquant via des API ou des messages."
            ),
            "components": [
                "API Gateway",
                "Service Utilisateurs",
                "Service Métier",
                "Service Paiement",
                "Service de données"
            ],
            "advantages": [
                "Mise à l'échelle indépendante des services",
                "Déploiement indépendant",
                "Bonne séparation des responsabilités"
            ],
            "limitations": [
                "Complexité opérationnelle plus élevée",
                "Communication réseau entre services",
                "Supervision et sécurité distribuées nécessaires"
            ]
        },
        "event_driven": {
            "name": "Architecture événementielle",
            "description": (
                "Les composants communiquent principalement "
                "par des événements asynchrones."
            ),
            "components": [
                "Producteurs d'événements",
                "Broker de messages",
                "Consommateurs",
                "Services métier",
                "Base de données"
            ],
            "advantages": [
                "Faible couplage entre producteurs et consommateurs",
                "Traitement asynchrone",
                "Bonne adaptation aux flux d'événements"
            ],
            "limitations": [
                "Gestion de la cohérence éventuelle",
                "Traçabilité des événements plus complexe",
                "Infrastructure de messagerie nécessaire"
            ]
        },
        "serverless": {
            "name": "Architecture Serverless",
            "description": (
                "Des fonctions exécutées à la demande "
                "sur une infrastructure gérée."
            ),
            "components": [
                "Client",
                "API Gateway",
                "Fonctions serverless",
                "Services managés",
                "Stockage cloud"
            ],
            "advantages": [
                "Mise à l'échelle automatique",
                "Infrastructure serveur réduite à gérer",
                "Adaptée aux traitements ponctuels"
            ],
            "limitations": [
                "Dépendance au fournisseur cloud",
                "Limites possibles sur la durée d'exécution",
                "Surveillance des coûts nécessaire"
            ]
        },
        "data_oriented": {
            "name": "Architecture orientée données",
            "description": (
                "Une architecture organisée autour de l'ingestion, "
                "du traitement, du stockage et de l'exploitation des données."
            ),
            "components": [
                "Sources de données",
                "Pipeline d'ingestion",
                "Moteur de traitement",
                "Data Lake / Data Warehouse",
                "API et tableaux de bord"
            ],
            "advantages": [
                "Adaptée aux grands volumes de données",
                "Séparation des étapes de traitement",
                "Facilite l'analyse et l'exploitation des données"
            ],
            "limitations": [
                "Gestion des pipelines nécessaire",
                "Qualité et gouvernance des données essentielles",
                "Infrastructure potentiellement coûteuse"
            ]
        }
    }

    KEYWORDS = {
        "microservices": [
            "independent services", "independent modules",
            "independent deployment", "multiple teams",
            "distributed system", "scalable services",
            "microservices", "services independently",
            "services autonomes", "déploiement indépendant",
            "plusieurs équipes"
        ],
        "event_driven": [
            "event", "events", "event-driven", "asynchronous",
            "asynchronously", "message broker", "real-time events",
            "notifications", "streaming", "événement",
            "événements", "asynchrone", "messagerie",
            "traitement en temps réel"
        ],
        "serverless": [
            "serverless", "cloud functions", "lambda functions",
            "functions as a service", "on demand execution",
            "automatic scaling", "pay per execution",
            "fonctions à la demande", "sans serveur"
        ],
        "data_oriented": [
            "big data", "large volumes of data", "data pipeline",
            "data warehouse", "data lake", "data processing",
            "data analytics", "machine learning", "data ingestion",
            "grands volumes de données", "entrepôt de données",
            "pipeline de données", "apprentissage automatique"
        ],
        "layered_monolith": [
            "simple application", "centralized application",
            "single application", "small application",
            "application centralisée", "application simple"
        ]
    }

    AMBIGUOUS_TERMS = [
        "fast", "quick", "easy", "user-friendly",
        "efficient", "robust", "secure", "flexible",
        "high performance", "as soon as possible",
        "appropriate", "sufficient", "good performance",
        "rapide", "facile", "simple à utiliser",
        "convivial", "efficace", "sécurisé",
        "performant", "flexible", "adapté",
        "suffisant", "dans les meilleurs délais"
    ]

    def detect_ambiguities(self, requirement: str) -> list[dict[str, str]]:
        """Repère les expressions vagues qui nécessitent une précision."""

        text = requirement.lower()
        findings = []

        for term in self.AMBIGUOUS_TERMS:
            pattern = r"\b" + re.escape(term) + r"\b"

            if re.search(pattern, text):
                findings.append({
                    "term": term,
                    "problem": (
                        "Terme subjectif ou non mesurable : "
                        "sa signification doit être précisée."
                    ),
                    "suggestion": (
                        "Définir un indicateur mesurable, une valeur cible "
                        "et des conditions de vérification."
                    )
                })

        return findings

    def _calculate_scores(
        self,
        requirements: list[str]
    ) -> dict[str, int]:
        """Calcule les scores des architectures à partir des mots-clés."""

        scores = {
            architecture: 0
            for architecture in self.ARCHITECTURES
        }

        for requirement in requirements:
            text = requirement.lower()

            for architecture, keywords in self.KEYWORDS.items():
                for keyword in keywords:
                    if keyword in text:
                        scores[architecture] += 2

        # En l'absence d'indice particulier, le monolithe en couches
        # constitue une recommandation de départ simple.
        if max(scores.values()) == 0:
            scores["layered_monolith"] = 2

        return scores

    def _build_mermaid(self, architecture: str) -> str:
        """Génère un diagramme Mermaid selon le style sélectionné."""

        diagrams = {
            "layered_monolith": """
flowchart TD
    A[Utilisateur] --> B[Interface utilisateur]
    B --> C[API / Contrôleurs]
    C --> D[Couche Services]
    D --> E[Couche Repository]
    E --> F[(Base de données)]
""",
            "microservices": """
flowchart TD
    A[Clients] --> B[API Gateway]
    B --> C[Service Utilisateurs]
    B --> D[Service Métier]
    B --> E[Service Paiement]
    C --> F[(Base de données)]
    D --> G[(Base de données)]
    E --> H[(Base de données)]
""",
            "event_driven": """
flowchart TD
    A[Producteurs] --> B[Broker de messages]
    B --> C[Consommateur 1]
    B --> D[Consommateur 2]
    C --> E[(Base de données)]
    D --> E
""",
            "serverless": """
flowchart TD
    A[Client] --> B[API Gateway]
    B --> C[Fonction 1]
    B --> D[Fonction 2]
    C --> E[Services managés]
    D --> E
    E --> F[(Stockage cloud)]
""",
            "data_oriented": """
flowchart TD
    A[Sources de données] --> B[Ingestion]
    B --> C[Traitement des données]
    C --> D[(Data Lake / Warehouse)]
    D --> E[API / Analytics]
    E --> F[Tableaux de bord]
"""
        }

        return diagrams[architecture].strip()

    def analyze(
        self,
        requirements: list[str]
    ) -> dict[str, Any]:
        """Analyse les exigences et recommande une architecture."""

        if not requirements:
            raise ValueError("La liste des exigences est vide.")

        clean_requirements = [
            requirement.strip()
            for requirement in requirements
            if isinstance(requirement, str) and requirement.strip()
        ]

        if not clean_requirements:
            raise ValueError(
                "Aucune exigence textuelle valide n'a été fournie."
            )

        # Classification FR/NFR
        classified_requirements = []

        for requirement in clean_requirements:
            classification = classify_requirement(requirement)

            classified_requirements.append({
                **classification,
                "ambiguities": self.detect_ambiguities(requirement)
            })

        # Calcul des scores architecturaux
        scores = self._calculate_scores(clean_requirements)

        ranked_architectures = sorted(
            scores.items(),
            key=lambda item: item[1],
            reverse=True
        )

        recommended_key = ranked_architectures[0][0]
        recommended = self.ARCHITECTURES[recommended_key]

        # Conversion des scores en pourcentages indicatifs
        total_score = sum(scores.values())

        if total_score > 0:
            percentages = {
                key: round((score / total_score) * 100, 2)
                for key, score in scores.items()
            }
        else:
            percentages = {
                key: 0.0 for key in scores
            }

        # Construction du classement
        ranking = []

        for key, score in ranked_architectures:
            architecture = self.ARCHITECTURES[key]

            ranking.append({
                "id": key,
                "name": architecture["name"],
                "score": score,
                "percentage": percentages[key],
                "description": architecture["description"]
            })

        # Résumé des ambiguïtés
        ambiguity_count = sum(
            len(item["ambiguities"])
            for item in classified_requirements
        )

        return {
            "requirements_count": len(clean_requirements),
            "classification": classified_requirements,
            "ambiguity_count": ambiguity_count,
            "recommendation": {
                "id": recommended_key,
                "name": recommended["name"],
                "description": recommended["description"],
                "score": scores[recommended_key],
                "percentage": percentages[recommended_key],
                "components": recommended["components"],
                "advantages": recommended["advantages"],
                "limitations": recommended["limitations"]
            },
            "ranking": ranking,
            "diagram": self._build_mermaid(recommended_key),
            "method": (
                "Moteur de décision personnalisé basé sur "
                "des règles et des mots-clés architecturaux."
            )
        }


architecture_service = ArchitectureService()


def analyze_requirements(requirements: list[str]) -> dict[str, Any]:
    return architecture_service.analyze(requirements)
