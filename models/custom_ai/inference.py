import json
import os
import re
import torch
from models.custom_ai.config import (
    ARCHITECTURES,
    COMPONENT_TAGS,
    CRITERIA_KEYS,
    RISK_TAGS,
    CustomAIConfig,
    ai_config,
)
from models.custom_ai.model import load_checkpoint
from models.custom_ai.tokenizer import ArchitectureTokenizer


ARCH_DESCRIPTIONS = {
    "Monolithique": "Application unifiée regroupant l'interface, la logique métier et l'accès aux données dans un seul livrable déployable.",
    "Microservices": "Architecture distribuée découpée en services métier autonomes, chacun gérant ses données et déployable indépendamment.",
    "Serverless": "Architecture événementielle exécutant des fonctions managées à la demande (FaaS) avec mise à l'échelle automatique à zéro.",
}

ARCH_PROS = {
    "Monolithique": [
        "Simplicité de développement, de débogage et de déploiement initial",
        "Latence interne minimale (appels en mémoire, transactions ACID directes)",
        "Coût d'infrastructure maîtrisé pour une petite équipe",
    ],
    "Microservices": [
        "Scalabilité horizontale granulaire par domaine métier",
        "Isolation des pannes et déploiements indépendants par équipe",
        "Flexibilité technologique selon les besoins de chaque service",
    ],
    "Serverless": [
        "Paiement strictement à l'exécution (coût nul en période d'inactivité)",
        "Élasticité automatique face aux pics de charge imprévisibles",
        "Zéro administration de serveurs ou d'infrastructure système",
    ],
}

ARCH_CONS = {
    "Monolithique": [
        "Scalabilité globale uniquement (impossible de scaler un seul module)",
        "Risque de couplage fort si la modularité interne n'est pas disciplinée",
    ],
    "Microservices": [
        "Complexité opérationnelle élevée (orchestration, réseau, observabilité)",
        "Coût d'infrastructure et d'équipe plus important dès le démarrage",
    ],
    "Serverless": [
        "Démarrages à froid (cold starts) pouvant affecter les requêtes synchrones",
        "Dépendance forte au fournisseur cloud et contraintes de durée d'exécution",
    ],
}

COMPONENT_LABELS = {
    "auth": ("AuthService", "Authentification & RBAC"),
    "catalog_search": ("CatalogService", "Catalogue & Recherche"),
    "orders_transactions": ("OrderService", "Commandes & Transactions"),
    "payments": ("PaymentService", "Paiement & Facturation"),
    "analytics_reporting": ("AnalyticsService", "Statistiques & Rapports"),
    "notifications": ("NotificationService", "Notifications Email/SMS"),
    "realtime_events": ("EventIngestor", "Flux Temps Réel & Webhooks"),
    "media_storage": ("StorageService", "Gestion Documents & Médias"),
    "admin_panel": ("AdminModule", "Back-office Administration"),
    "api_gateway": ("APIGateway", "Passerelle API & Routage"),
    "cache_redis": ("CacheLayer", "Cache Mémoire (Redis)"),
    "async_queue": ("MessageBroker", "File Asynchrone / Broker"),
    "audit_security": ("SecurityAudit", "Chiffrement & Audit Logs"),
}

RISK_MESSAGES = {
    "high_concurrency": "Montée en charge élevée nécessitant un dimensionnement réseau et base de données rigoureux.",
    "strict_security": "Exigences de sécurité strictes imposant chiffrement TLS, gestion des secrets et audit.",
    "low_budget": "Contrainte budgétaire forte limitant le recours à une infrastructure distribuée complexe.",
    "rapid_mvp": "Délai de mise sur le marché court favorisant une architecture simple à livrer.",
    "distributed_complexity": "Complexité liée à la cohérence distribuée, au traçage et à la résilience réseau.",
    "cold_start_risk": "Risque de latence ponctuelle (cold start) sur les fonctions peu sollicitées.",
}

MISSING_INFO_LABELS = {
    "missing_sla": "Objectif précis de disponibilité (SLA, ex: 99.9%) et temps de réponse maximal non spécifiés.",
    "missing_budget": "Budget d'hébergement et coûts opérationnels cibles non précisés dans le cahier des charges.",
    "missing_team_size": "Taille et expérience de l'équipe de développement non mentionnées.",
}


class CustomArchitectureEngine:
    """Inference engine wrapping the from-scratch ArchTransformerNet and ArchitectureTokenizer."""

    def __init__(self, cfg: CustomAIConfig = ai_config):
        self.cfg = cfg
        self.tokenizer: ArchitectureTokenizer | None = None
        self.model = None
        self.checkpoint_meta: dict = {}
        self.load()

    @property
    def is_ready(self) -> bool:
        return self.model is not None and self.tokenizer is not None

    def load(self) -> bool:
        """Load trained weights and vocabulary if present on disk."""
        if os.path.exists(self.cfg.model_path) and os.path.exists(self.cfg.vocab_path):
            self.tokenizer = ArchitectureTokenizer.load(self.cfg.vocab_path)
            self.model, self.checkpoint_meta = load_checkpoint(self.cfg, self.cfg.model_path)
            return True
        return False

    def get_model_info(self) -> dict:
        """Expose model metadata, dataset stats, training history and test metrics for UI/API."""
        history = {}
        if os.path.exists(self.cfg.history_path):
            with open(self.cfg.history_path, "r", encoding="utf-8") as f:
                history = json.load(f)

        eval_report = {}
        if os.path.exists(self.cfg.eval_report_path):
            with open(self.cfg.eval_report_path, "r", encoding="utf-8") as f:
                eval_report = json.load(f)

        dataset_meta = {}
        dataset_path = "datasets/architecture_dataset.json"
        if os.path.exists(dataset_path):
            with open(dataset_path, "r", encoding="utf-8") as f:
                dataset_meta = json.load(f).get("metadata", {})

        return {
            "model_name": self.cfg.model_name,
            "architecture_type": "PyTorch Multi-Task Transformer Encoder (From Scratch)",
            "is_trained": self.is_ready,
            "device": self.cfg.device,
            "max_length": self.cfg.max_length,
            "vocab_size": self.tokenizer.vocab_size if self.tokenizer else 0,
            "total_parameters": self.checkpoint_meta.get("total_parameters", history.get("total_parameters", 0)),
            "trainable_parameters": self.checkpoint_meta.get("trainable_parameters", history.get("trainable_parameters", 0)),
            "hyperparameters": self.checkpoint_meta.get("hyperparameters", history.get("hyperparameters", {})),
            "dataset": dataset_meta,
            "training": history,
            "evaluation": eval_report,
        }

    def predict_architecture(self, fr: list[str], nfr: list[str]) -> dict:
        """Run neural inference on extracted FR/NFR requirements and return structured analysis."""
        if not self.is_ready:
            raise RuntimeError(
                "Le modèle neuronal custom n'est pas encore entraîné. "
                "Exécutez `python -m training.train` avant de lancer l'inférence."
            )

        formatted = self.tokenizer.format_requirements_input(fr, nfr)
        input_ids, attention_mask = self.tokenizer.encode(formatted)
        ids_t = torch.tensor([input_ids], dtype=torch.long, device=self.cfg.device)
        mask_t = torch.tensor([attention_mask], dtype=torch.long, device=self.cfg.device)

        with torch.no_grad():
            outputs = self.model(ids_t, mask_t)
            arch_probs = torch.softmax(outputs["arch_logits"], dim=-1)[0].cpu().tolist()
            score_matrix = outputs["score_preds"][0].cpu().tolist()  # (3, 7)
            comp_probs = torch.sigmoid(outputs["component_logits"])[0].cpu().tolist()
            risk_probs = torch.sigmoid(outputs["risk_logits"])[0].cpu().tolist()

        best_idx = int(max(range(len(ARCHITECTURES)), key=lambda i: arch_probs[i]))
        recommended_name = ARCHITECTURES[best_idx]
        rec_confidence = round(arch_probs[best_idx] * 100, 2)

        active_components = [
            {"tag": tag, "probability": round(prob, 3)}
            for tag, prob in zip(COMPONENT_TAGS, comp_probs)
            if prob >= self.cfg.confidence_threshold
        ]
        # Guarantee at least core functional components if specification is short
        if not active_components:
            top_indices = sorted(range(len(comp_probs)), key=lambda i: comp_probs[i], reverse=True)[:3]
            active_components = [
                {"tag": COMPONENT_TAGS[i], "probability": round(comp_probs[i], 3)}
                for i in top_indices
            ]

        active_risks = [
            tag for tag, prob in zip(RISK_TAGS, risk_probs)
            if prob >= self.cfg.confidence_threshold
        ]

        # Build per-architecture structured comparison
        architectures_out = []
        fr_preview = fr[:2] if fr else ["Aucune exigence fonctionnelle précisée"]
        nfr_preview = nfr[:2] if nfr else ["Aucune exigence non fonctionnelle précisée"]

        for idx, arch_name in enumerate(ARCHITECTURES):
            scores_dict = {
                crit: max(1, min(5, int(round(score_matrix[idx][c_idx]))))
                for c_idx, crit in enumerate(CRITERIA_KEYS)
            }
            arch_risks = [
                RISK_MESSAGES[r] for r in active_risks if r in RISK_MESSAGES
            ] or ["Risques standards liés à la maintenance évolutive."]

            justification = (
                f"Score global prédit : {sum(scores_dict.values())}/35 "
                f"(probabilité modèle : {round(arch_probs[idx] * 100, 1)}%). "
                f"Évaluée sur {len(fr)} FR (ex: « {fr_preview[0][:80]} ») et "
                f"{len(nfr)} NFR (ex: « {nfr_preview[0][:80]} »)."
            )

            architectures_out.append({
                "name": arch_name,
                "description": ARCH_DESCRIPTIONS[arch_name],
                "avantages": ARCH_PROS[arch_name],
                "inconvenients": ARCH_CONS[arch_name],
                "risques": arch_risks[:3],
                "scores": scores_dict,
                "justification": justification,
            })

        # Technologies derived from recommended architecture + active components
        tech_map = {
            "Monolithique": ["FastAPI / Django", "PostgreSQL", "Docker"],
            "Microservices": ["FastAPI Services", "API Gateway", "PostgreSQL", "Kubernetes"],
            "Serverless": ["Cloud Functions / AWS Lambda", "API Gateway", "DynamoDB / S3"],
        }
        technologies = list(tech_map[recommended_name])
        active_comp_tags = {c["tag"] for c in active_components}
        if "cache_redis" in active_comp_tags and "Redis" not in technologies:
            technologies.append("Redis")
        if "async_queue" in active_comp_tags:
            technologies.append("RabbitMQ / SQS")
        if "auth" in active_comp_tags:
            technologies.append("JWT / OAuth2")

        missing_info = [MISSING_INFO_LABELS[r] for r in active_risks if r in MISSING_INFO_LABELS]
        if len(nfr) == 0:
            missing_info.append("Aucune exigence non fonctionnelle (NFR) n'a été fournie dans le document.")

        hypotheses = [
            f"Architecture recommandée sélectionnée avec une confiance de {rec_confidence}% par {self.cfg.model_name}.",
            f"{len(active_components)} composants techniques principaux identifiés à partir des exigences.",
        ]

        return {
            "project_summary": (
                f"Analyse neuronale de {len(fr)} exigences fonctionnelles et {len(nfr)} exigences "
                f"non fonctionnelles. L'architecture {recommended_name} obtient la meilleure adéquation "
                f"({rec_confidence}% de confiance)."
            ),
            "architectures": architectures_out,
            "recommended_architecture": {
                "name": recommended_name,
                "confidence": rec_confidence,
                "probabilities": {
                    ARCHITECTURES[i]: round(arch_probs[i] * 100, 2)
                    for i in range(len(ARCHITECTURES))
                },
                "justification": (
                    f"Le modèle neuronal {self.cfg.model_name} recommande l'architecture {recommended_name} "
                    f"(confiance : {rec_confidence}%) au regard des {len(fr)} exigences fonctionnelles et "
                    f"{len(nfr)} contraintes non fonctionnelles analysées."
                ),
                "technologies": technologies,
                "conditions_changement": (
                    "Une évolution significative du trafic simultané, du nombre d'équipes ou des contraintes "
                    "de budget/latence peut justifier une réévaluation."
                ),
            },
            "predicted_components": active_components,
            "predicted_risks": active_risks,
            "hypotheses": hypotheses,
            "informations_manquantes": missing_info,
        }


def _safe_node_id(name: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_]", "_", name)


def build_mermaid_diagrams(analysis: dict, fr: list[str] | None = None, nfr: list[str] | None = None) -> dict[str, str]:
    """
    Generate 3 coherent Mermaid diagrams directly from the neural model's structured outputs
    (recommended architecture, predicted components, and risk profile).
    """
    rec = analysis.get("recommended_architecture", {})
    arch_name = rec.get("name", "Monolithique")
    comp_items = analysis.get("predicted_components", [])
    comp_tags = [c["tag"] for c in comp_items] if comp_items else ["auth", "orders_transactions", "admin_panel"]

    domain_tags = [t for t in comp_tags if t not in ("api_gateway", "cache_redis", "async_queue", "audit_security")]
    infra_tags = [t for t in comp_tags if t in ("api_gateway", "cache_redis", "async_queue", "audit_security")]
    if not domain_tags:
        domain_tags = ["auth", "admin_panel"]

    # 1. Global Architecture Diagram (adapts topology to Monolithique / Microservices / Serverless)
    global_lines = ["flowchart TD", '  Users["Utilisateurs / Clients"] --> UI["Interface Web (Streamlit / Frontend)"]']

    if arch_name == "Microservices":
        global_lines.append('  UI --> GW["API Gateway & Routage"]')
        global_lines.append('  subgraph MS["Services Métiers Distribués"]')
        for tag in domain_tags[:5]:
            node_id, label = COMPONENT_LABELS[tag]
            global_lines.append(f'    {node_id}["{label}"]')
            global_lines.append(f'    {node_id} --> DB_{node_id}[("DB {node_id}")]')
        global_lines.append("  end")
        for tag in domain_tags[:5]:
            node_id, _ = COMPONENT_LABELS[tag]
            global_lines.append(f"  GW --> {node_id}")
        if "async_queue" in infra_tags:
            global_lines.append('  MS --> MQ["Message Broker Asynchrone"]')
        if "cache_redis" in infra_tags:
            global_lines.append('  MS --> Cache["Cache Redis"]')

    elif arch_name == "Serverless":
        global_lines.append('  UI --> GW["API Gateway Managée"]')
        global_lines.append('  subgraph FaaS["Fonctions Serverless (FaaS)"]')
        for tag in domain_tags[:5]:
            node_id, label = COMPONENT_LABELS[tag]
            global_lines.append(f'    Fn_{node_id}["Fn: {label}"]')
        global_lines.append("  end")
        for tag in domain_tags[:5]:
            node_id, _ = COMPONENT_LABELS[tag]
            global_lines.append(f"  GW --> Fn_{node_id}")
        global_lines.append('  FaaS --> CloudDB[("Base Managée / Object Storage")]')
        if "async_queue" in infra_tags or "realtime_events" in domain_tags:
            global_lines.append('  Events["Événements / Webhooks"] --> FaaS')

    else:  # Monolithique
        global_lines.append('  UI --> Mono["Application Monolithique Modulaire"]')
        global_lines.append('  subgraph Core["Modules Internes"]')
        for tag in domain_tags[:5]:
            node_id, label = COMPONENT_LABELS[tag]
            global_lines.append(f'    {node_id}["{label}"]')
        global_lines.append("  end")
        global_lines.append("  Mono --> Core")
        global_lines.append('  Core --> MainDB[("Base de Données Relationnelle")]')
        if "cache_redis" in infra_tags:
            global_lines.append('  Core --> Cache["Cache Redis"]')

    # 2. Component Diagram (driven by predicted_components)
    comp_lines = [
        "flowchart LR",
        f'  subgraph App["Composants Détectés ({arch_name})"]',
    ]
    for tag in domain_tags:
        node_id, label = COMPONENT_LABELS[tag]
        comp_lines.append(f'    C_{node_id}["{label}"]')
    for tag in infra_tags:
        node_id, label = COMPONENT_LABELS[tag]
        comp_lines.append(f'    I_{node_id}["{label}"]')
    comp_lines.append("  end")

    entry_node = "I_APIGateway" if "api_gateway" in infra_tags else f"C_{COMPONENT_LABELS[domain_tags[0]][0]}"
    if "api_gateway" in infra_tags:
        for tag in domain_tags[:4]:
            node_id, _ = COMPONENT_LABELS[tag]
            comp_lines.append(f"  I_APIGateway --> C_{node_id}")
    if "audit_security" in infra_tags:
        comp_lines.append(f"  {entry_node} --> I_SecurityAudit")
    if "cache_redis" in infra_tags and domain_tags:
        comp_lines.append(f"  C_{COMPONENT_LABELS[domain_tags[0]][0]} --> I_CacheLayer")
    if "async_queue" in infra_tags and "notifications" in domain_tags:
        comp_lines.append("  I_MessageBroker --> C_NotificationService")

    # 3. Deployment Diagram (adapts infrastructure nodes to recommended architecture)
    deploy_lines = [
        "flowchart TD",
        '  Client["Navigateur / Client Mobile"] -->|HTTPS TLS| Edge["Pare-feu / Reverse Proxy"]',
    ]
    if arch_name == "Microservices":
        deploy_lines.extend([
            '  subgraph Cluster["Cluster Conteneurs (Kubernetes / Docker)"]',
            '    GWNode["Pod API Gateway"]',
            '    SvcNodes["Pods Microservices Métiers"]',
            '    BrokerNode["Pod Message Broker"]',
            "  end",
            '  Edge --> GWNode',
            '  GWNode --> SvcNodes',
            '  SvcNodes --> BrokerNode',
            '  SvcNodes --> DBCluster[("Cluster Bases de Données")]',
        ])
    elif arch_name == "Serverless":
        deploy_lines.extend([
            '  subgraph Cloud["Plateforme Cloud Managée"]',
            '    CDN["CDN & Hébergement Statique"]',
            '    APIGW["API Gateway Managée"]',
            '    Lambda["Runtime Fonctions FaaS"]',
            '    ManagedDB[("Base Managée & Stockage Objet")]',
            "  end",
            "  Edge --> CDN",
            "  Edge --> APIGW",
            "  APIGW --> Lambda",
            "  Lambda --> ManagedDB",
        ])
    else:
        deploy_lines.extend([
            '  subgraph Server["Serveur Applicatif (VM / Conteneur Unique)"]',
            '    WebApp["Serveur Web & API Monolithique"]',
            '    Worker["Tâches Planifiées"]',
            "  end",
            '  Edge --> WebApp',
            '  WebApp --> DBServer[("Serveur Base de Données + Sauvegardes")]',
        ])

    return {
        "global_architecture": "\n".join(global_lines),
        "component_diagram": "\n".join(comp_lines),
        "deployment_diagram": "\n".join(deploy_lines),
    }


_engine_instance: CustomArchitectureEngine | None = None


def get_architecture_engine() -> CustomArchitectureEngine:
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = CustomArchitectureEngine(ai_config)
    return _engine_instance
