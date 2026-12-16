
import re
from typing import Any


class DiagramService:
    """Générateur de diagrammes métier à partir des exigences."""

    ENTITY_PATTERNS = {
        "User": ["user", "users", "utilisateur", "utilisateurs"],
        "Customer": ["customer", "customers", "client", "clients"],
        "Administrator": ["administrator", "admin", "administrateur"],
        "Product": ["product", "products", "produit", "produits"],
        "Order": ["order", "orders", "commande", "commandes"],
        "Payment": ["payment", "payments", "paiement", "paiements"],
        "Account": ["account", "accounts", "compte", "comptes"],
        "Document": ["document", "documents", "file", "files", "fichier"],
        "Notification": ["notification", "notifications"],
        "Course": ["course", "courses", "cours"],
        "Student": ["student", "students", "étudiant", "étudiants"],
        "Teacher": ["teacher", "teachers", "enseignant", "enseignants"],
        "Appointment": ["appointment", "appointments", "rendez-vous"],
        "Reservation": ["reservation", "reservations", "réservation"],
        "Report": ["report", "reports", "rapport", "rapports"],
        "Message": ["message", "messages"],
        "Category": ["category", "categories", "catégorie"],
        "Review": ["review", "reviews", "avis", "commentaire"],
        "Subscription": ["subscription", "subscriptions", "abonnement"]
    }

    ACTION_PATTERNS = [
        (r"\b(create|register|add|enroll|inscrire|créer|ajouter)\b",
         "Créer"),
        (r"\b(login|log in|authenticate|connect|connexion)\b",
         "S'authentifier"),
        (r"\b(update|modify|edit|modifier|mettre à jour)\b",
         "Modifier"),
        (r"\b(delete|remove|supprimer|retirer)\b",
         "Supprimer"),
        (r"\b(search|find|chercher|rechercher)\b",
         "Rechercher"),
        (r"\b(view|display|consult|show|afficher|consulter)\b",
         "Consulter"),
        (r"\b(pay|payment|payer|paiement)\b",
         "Effectuer un paiement"),
        (r"\b(send|notify|notification|envoyer)\b",
         "Envoyer une notification"),
        (r"\b(upload|import|téléverser|charger)\b",
         "Importer"),
        (r"\b(download|export|télécharger|exporter)\b",
         "Exporter"),
        (r"\b(generate|create report|générer)\b",
         "Générer"),
        (r"\b(track|monitor|suivre|surveiller)\b",
         "Suivre"),
        (r"\b(book|reserve|réserver)\b",
         "Réserver"),
        (r"\b(reset|recover|réinitialiser)\b",
         "Réinitialiser"),
        (r"\b(analyze|analyse|analyser)\b",
         "Analyser")
    ]

    def _normalize(self, text: str) -> str:
        return re.sub(r"\s+", " ", text.lower()).strip()

    def _safe_label(self, text: str, max_length: int = 55) -> str:
        """Nettoie un libellé pour l'utiliser dans Mermaid."""

        text = re.sub(r"[\r\n]+", " ", str(text))
        text = text.replace('"', "'")
        text = text.replace("[", "(").replace("]", ")")
        text = text.replace("{", "(").replace("}", ")")
        text = text.replace("|", "/")
        text = text.replace("#", "")
        text = re.sub(r"\s+", " ", text).strip()

        if len(text) > max_length:
            text = text[:max_length - 3] + "..."

        return text

    def _extract_entities(self, requirements: list[str]) -> list[str]:
        """Détecte les entités métier connues dans les exigences."""

        combined_text = self._normalize(" ".join(requirements))
        entities = []

        for entity, aliases in self.ENTITY_PATTERNS.items():
            found = any(
                re.search(
                    r"(?<!\w)" + re.escape(alias.lower()) + r"(?!\w)",
                    combined_text
                )
                for alias in aliases
            )

            if found:
                entities.append(entity)

        if not entities:
            entities = ["User", "System"]

        return entities

    def _extract_actions(self, requirements: list[str]) -> list[str]:
        """Détecte les opérations métier exprimées dans les exigences."""

        actions = []
        seen = set()

        for requirement in requirements:
            text = self._normalize(requirement)

            for pattern, action in self.ACTION_PATTERNS:
                if re.search(pattern, text) and action not in seen:
                    actions.append(action)
                    seen.add(action)

        if not actions:
            actions = ["Consulter", "Gérer"]

        return actions[:12]

    def _detect_actors(self, requirements: list[str]) -> list[str]:
        """Identifie les acteurs probables du système."""

        text = self._normalize(" ".join(requirements))
        actors = []

        actor_patterns = [
            ("Utilisateur", ["user", "users", "utilisateur", "utilisateurs"]),
            ("Administrateur", ["administrator", "admin", "administrateur"]),
            ("Client", ["customer", "client", "customers"]),
            ("Étudiant", ["student", "étudiant", "étudiants"]),
            ("Enseignant", ["teacher", "enseignant", "professor"])
        ]

        for actor, aliases in actor_patterns:
            if any(
                re.search(
                    r"(?<!\w)" + re.escape(alias) + r"(?!\w)",
                    text
                )
                for alias in aliases
            ):
                actors.append(actor)

        return actors or ["Utilisateur"]

    def generate_use_case(
        self,
        requirements: list[str],
        actors: list[str],
        actions: list[str]
    ) -> str:
        """Construit un diagramme de cas d'utilisation."""

        lines = [
            "flowchart LR",
            "    subgraph SYSTEM[Systeme logiciel]",
            "        direction TB"
        ]

        for index, action in enumerate(actions, start=1):
            lines.append(
                f'        UC{index}(("{self._safe_label(action)}"))'
            )

        lines.append("    end")

        for index, actor in enumerate(actors, start=1):
            actor_id = f"ACT{index}"
            lines.append(
                f'    {actor_id}(["{self._safe_label(actor)}"])'
            )

            for use_case_index in range(1, len(actions) + 1):
                lines.append(
                    f"    {actor_id} --- UC{use_case_index}"
                )

        return "\n".join(lines)

    def generate_class_diagram(
        self,
        entities: list[str],
        actions: list[str]
    ) -> str:
        """Construit une première représentation des classes métier."""

        lines = ["classDiagram"]

        attributes = {
            "User": ["id", "name", "email"],
            "Customer": ["id", "name", "email"],
            "Administrator": ["id", "name", "role"],
            "Product": ["id", "name", "price"],
            "Order": ["id", "date", "status"],
            "Payment": ["id", "amount", "status"],
            "Account": ["id", "username", "password"],
            "Document": ["id", "name", "type"],
            "Notification": ["id", "content", "date"],
            "Course": ["id", "title", "description"],
            "Student": ["id", "name", "email"],
            "Teacher": ["id", "name", "speciality"],
            "Appointment": ["id", "date", "status"],
            "Reservation": ["id", "date", "status"],
            "Report": ["id", "title", "createdAt"],
            "Message": ["id", "content", "createdAt"],
            "Category": ["id", "name"],
            "Review": ["id", "rating", "comment"],
            "Subscription": ["id", "startDate", "status"],
            "System": ["id", "status"]
        }

        for entity in entities:
            lines.append(f"    class {entity} {{")

            for attribute in attributes.get(
                entity,
                ["id", "name"]
            ):
                lines.append(f"        +{attribute}")

            lines.append("    }")

        # Associations indicatives déduites des entités détectées.
        relations = [
            ("User", "Order", "1", "0..*"),
            ("Customer", "Order", "1", "0..*"),
            ("Order", "Product", "1", "1..*"),
            ("Order", "Payment", "1", "0..1"),
            ("User", "Account", "1", "1"),
            ("User", "Notification", "1", "0..*"),
            ("Student", "Course", "0..*", "0..*"),
            ("Teacher", "Course", "1", "0..*"),
            ("User", "Document", "1", "0..*"),
            ("User", "Review", "1", "0..*"),
            ("Product", "Category", "0..*", "1")
        ]

        for source, target, left, right in relations:
            if source in entities and target in entities:
                lines.append(
                    f"    {source} \"{left}\" --> \"{right}\" {target}"
                )

        # Les opérations sont affectées à une classe métier centrale
        # lorsque celle-ci existe.
        central_class = (
            "User" if "User" in entities
            else entities[0]
        )

        for action in actions[:6]:
            method = re.sub(
                r"[^a-zA-Z0-9]",
                "",
                action.title()
            )

            lines.append(
                f"    {central_class} : +{method}()"
            )

        return "\n".join(lines)

    def generate_sequence_diagram(
        self,
        actors: list[str],
        actions: list[str]
    ) -> str:
        """Construit un scénario de séquence simplifié."""

        actor = self._safe_label(actors[0], 30)

        lines = [
            "sequenceDiagram",
            f"    actor User as {actor}",
            "    participant UI as Interface",
            "    participant API as API",
            "    participant Service as Service metier",
            "    participant DB as Base de donnees",
            "",
            "    User->>UI: Demande une fonctionnalite"
        ]

        selected_actions = actions[:5]

        for action in selected_actions:
            label = self._safe_label(action)
            lines.extend([
                f"    UI->>API: {label}",
                "    API->>Service: Traiter la demande",
                "    Service->>DB: Lire ou modifier les donnees",
                "    DB-->>Service: Resultat",
                "    Service-->>API: Resultat du traitement",
                "    API-->>UI: Reponse"
            ])

        lines.append("    UI-->>User: Afficher le resultat")

        return "\n".join(lines)

    def generate_activity_diagram(
        self,
        actions: list[str]
    ) -> str:
        """Construit un workflow métier simplifié."""

        lines = [
            "flowchart TD",
            '    START(["Debut"])'
        ]

        previous = "START"

        for index, action in enumerate(actions[:8], start=1):
            node = f"ACT{index}"
            label = self._safe_label(action)

            lines.append(f'    {node}["{label}"]')
            lines.append(f"    {previous} --> {node}")

            previous = node

        lines.extend([
            '    CHECK{"Operation valide ?"}',
            f"    {previous} --> CHECK",
            '    CHECK -->|Oui| SUCCESS(["Fin : succes"])',
            '    CHECK -->|Non| ERROR["Signaler une erreur"]',
            "    ERROR --> START"
        ])

        return "\n".join(lines)

    def generate_component_diagram(
        self,
        architecture_id: str,
        entities: list[str],
        actions: list[str]
    ) -> str:
        """Génère une vue logique des composants."""

        lines = ["flowchart TB"]

        if architecture_id == "microservices":
            components = [
                ("CLIENT", "Interface utilisateur"),
                ("GATEWAY", "API Gateway"),
                ("USER", "Service utilisateurs"),
                ("BUSINESS", "Service metier"),
                ("DATA", "Service donnees"),
                ("DB", "Bases de donnees")
            ]

            for node, label in components:
                lines.append(f'    {node}["{label}"]')

            lines.extend([
                "    CLIENT --> GATEWAY",
                "    GATEWAY --> USER",
                "    GATEWAY --> BUSINESS",
                "    BUSINESS --> DATA",
                "    USER --> DB",
                "    DATA --> DB"
            ])

        elif architecture_id == "event_driven":
            components = [
                ("CLIENT", "Interface"),
                ("API", "API"),
                ("PRODUCER", "Producteurs"),
                ("BROKER", "Broker evenements"),
                ("CONSUMER", "Consommateurs"),
                ("DB", "Stockage")
            ]

            for node, label in components:
                lines.append(f'    {node}["{label}"]')

            lines.extend([
                "    CLIENT --> API",
                "    API --> PRODUCER",
                "    PRODUCER --> BROKER",
                "    BROKER --> CONSUMER",
                "    CONSUMER --> DB"
            ])

        elif architecture_id == "serverless":
            components = [
                ("CLIENT", "Client"),
                ("GATEWAY", "API Gateway"),
                ("FUNCTIONS", "Fonctions serverless"),
                ("SERVICES", "Services manages"),
                ("STORAGE", "Stockage cloud")
            ]

            for node, label in components:
                lines.append(f'    {node}["{label}"]')

            lines.extend([
                "    CLIENT --> GATEWAY",
                "    GATEWAY --> FUNCTIONS",
                "    FUNCTIONS --> SERVICES",
                "    SERVICES --> STORAGE"
            ])

        elif architecture_id == "data_oriented":
            components = [
                ("SOURCE", "Sources de donnees"),
                ("INGESTION", "Ingestion"),
                ("PROCESS", "Traitement"),
                ("STORAGE", "Data Lake / Warehouse"),
                ("API", "API Analytics"),
                ("DASHBOARD", "Tableaux de bord")
            ]

            for node, label in components:
                lines.append(f'    {node}["{label}"]')

            lines.extend([
                "    SOURCE --> INGESTION",
                "    INGESTION --> PROCESS",
                "    PROCESS --> STORAGE",
                "    STORAGE --> API",
                "    API --> DASHBOARD"
            ])

        else:
            components = [
                ("CLIENT", "Utilisateur"),
                ("UI", "Interface"),
                ("API", "API / Controleurs"),
                ("SERVICE", "Services metier"),
                ("REPOSITORY", "Repositories"),
                ("DB", "Base de donnees")
            ]

            for node, label in components:
                lines.append(f'    {node}["{label}"]')

            lines.extend([
                "    CLIENT --> UI",
                "    UI --> API",
                "    API --> SERVICE",
                "    SERVICE --> REPOSITORY",
                "    REPOSITORY --> DB"
            ])

        return "\n".join(lines)

    def generate_er_diagram(
        self,
        entities: list[str]
    ) -> str:
        """Construit un modèle conceptuel de données indicatif."""

        lines = ["erDiagram"]

        attributes = {
            "User": ["int id PK", "string name", "string email"],
            "Customer": ["int id PK", "string name", "string email"],
            "Administrator": ["int id PK", "string name"],
            "Product": ["int id PK", "string name", "float price"],
            "Order": ["int id PK", "date order_date", "string status"],
            "Payment": ["int id PK", "float amount", "string status"],
            "Account": ["int id PK", "string username"],
            "Document": ["int id PK", "string name", "string type"],
            "Notification": ["int id PK", "string content"],
            "Course": ["int id PK", "string title"],
            "Student": ["int id PK", "string name"],
            "Teacher": ["int id PK", "string name"],
            "Appointment": ["int id PK", "date appointment_date"],
            "Reservation": ["int id PK", "date reservation_date"],
            "Report": ["int id PK", "string title"],
            "Message": ["int id PK", "string content"],
            "Category": ["int id PK", "string name"],
            "Review": ["int id PK", "int rating"],
            "Subscription": ["int id PK", "string status"],
            "System": ["int id PK", "string status"]
        }

        for entity in entities:
            lines.append(f"    {entity} {{")

            for attribute in attributes.get(
                entity,
                ["int id PK", "string name"]
            ):
                parts = attribute.split(" ", 1)
                lines.append(
                    f"        {parts[0]} {parts[1]}"
                )

            lines.append("    }")

        relations = [
            ("User", "Order", "places", "1", "zero or many"),
            ("Customer", "Order", "places", "1", "zero or many"),
            ("Order", "Product", "contains", "zero or many", "zero or many"),
            ("Order", "Payment", "has", "1", "zero or one"),
            ("User", "Account", "owns", "1", "1"),
            ("User", "Notification", "receives", "1", "zero or many"),
            ("Student", "Course", "enrolls", "zero or many", "zero or many"),
            ("Teacher", "Course", "teaches", "1", "zero or many"),
            ("User", "Document", "owns", "1", "zero or many"),
            ("User", "Review", "writes", "1", "zero or many"),
            ("Product", "Category", "belongs_to", "zero or many", "1")
        ]

        for source, target, label, left, right in relations:
            if source in entities and target in entities:
                lines.append(
                    f"    {source} ||--o{{ {target} : {label}"
                )

        return "\n".join(lines)

    def generate_all(
        self,
        requirements: list[str],
        architecture_id: str = "layered_monolith"
    ) -> dict[str, Any]:
        """Génère l'ensemble des diagrammes adaptés aux exigences."""

        if not requirements:
            raise ValueError(
                "Impossible de générer les diagrammes sans exigences."
            )

        valid_requirements = [
            item.strip()
            for item in requirements
            if isinstance(item, str) and item.strip()
        ]

        if not valid_requirements:
            raise ValueError("Aucune exigence valide.")

        entities = self._extract_entities(valid_requirements)
        actions = self._extract_actions(valid_requirements)
        actors = self._detect_actors(valid_requirements)

        diagrams = {
            "use_case": {
                "title": "Diagramme de cas d'utilisation",
                "description": "Acteurs et fonctionnalités du système.",
                "language": "mermaid",
                "code": self.generate_use_case(
                    valid_requirements,
                    actors,
                    actions
                )
            },
            "class": {
                "title": "Diagramme de classes",
                "description": "Entités métier, attributs et associations.",
                "language": "mermaid",
                "code": self.generate_class_diagram(
                    entities,
                    actions
                )
            },
            "sequence": {
                "title": "Diagramme de séquence",
                "description": "Échanges entre les principaux composants.",
                "language": "mermaid",
                "code": self.generate_sequence_diagram(
                    actors,
                    actions
                )
            },
            "activity": {
                "title": "Diagramme d'activité",
                "description": "Enchaînement simplifié des opérations.",
                "language": "mermaid",
                "code": self.generate_activity_diagram(actions)
            },
            "component": {
                "title": "Diagramme de composants",
                "description": "Organisation logique des composants.",
                "language": "mermaid",
                "code": self.generate_component_diagram(
                    architecture_id,
                    entities,
                    actions
                )
            },
            "er": {
                "title": "Diagramme entité-association",
                "description": "Entités et relations de données indicatives.",
                "language": "mermaid",
                "code": self.generate_er_diagram(entities)
            }
        }

        return {
            "entities": entities,
            "actors": actors,
            "actions": actions,
            "diagrams": diagrams,
            "generation_method": (
                "Extraction de termes métier et règles de modélisation "
                "à partir des exigences."
            )
        }


diagram_service = DiagramService()


def generate_all_diagrams(
    requirements: list[str],
    architecture_id: str = "layered_monolith"
) -> dict[str, Any]:
    return diagram_service.generate_all(
        requirements,
        architecture_id
    )
