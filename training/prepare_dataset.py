import json
import os
import random
from collections import Counter
import pandas as pd

from models.custom_ai.config import ARCHITECTURES, COMPONENT_TAGS, CRITERIA_KEYS, RISK_TAGS


# ---------------------------------------------------------------------------
# 1. PROVENANCE DOCUMENTATION
# ---------------------------------------------------------------------------
# - "curated_base": Scenarios d'architecture logicielle rediges manuellement
#   a partir de cas d'etude classiques (MVP, PME, e-commerce, sante, IoT,
#   traitement evenementiel, fintech, SaaS multi-tenant), en coherence avec
#   les types d'exigences du fichier dataset/FR_NFR_Dataset.xlsx.
# - "synthetic_augmented": Variations combinatoires controlees (bilingues FR/EN,
#   reformulations, combinaisons variees d'exigences FR/NFR, profils de charge
#   et contraintes de budget) permettant au reseau de neurones d'apprendre des
#   correlations semantiques sans surapprendre quelques exemples.
# ---------------------------------------------------------------------------

FR_TEMPLATES = {
    "auth": {
        "fr": [
            "L'utilisateur peut créer un compte et s'authentifier par email et mot de passe.",
            "Le système doit gérer l'authentification sécurisée et la réinitialisation de mot de passe.",
            "L'application permet la connexion avec gestion des rôles et permissions.",
        ],
        "en": [
            "The system shall allow users to create an account and log in securely.",
            "Users must be able to reset their password and manage their profile.",
            "The platform shall support role-based access control for users and admins.",
        ],
    },
    "catalog_search": {
        "fr": [
            "Les utilisateurs peuvent rechercher et filtrer les articles du catalogue par catégorie.",
            "Le système propose un moteur de recherche multicritères sur les produits et services.",
        ],
        "en": [
            "Users can search and filter catalog items by category and keywords.",
            "The system shall provide full-text search across available resources.",
        ],
    },
    "orders_transactions": {
        "fr": [
            "Le client peut passer une commande, suivre son statut et consulter son historique.",
            "L'application gère le panier, la validation de commande et la facturation.",
        ],
        "en": [
            "Customers can place orders, track order status, and view purchase history.",
            "The system shall manage shopping carts, checkout workflows, and invoices.",
        ],
    },
    "payments": {
        "fr": [
            "Le système intègre le paiement en ligne par carte bancaire avec confirmation.",
            "L'utilisateur peut régler ses factures et télécharger ses reçus de paiement.",
        ],
        "en": [
            "The platform shall process online payments and generate transaction receipts.",
            "Users can pay invoices securely via integrated payment gateways.",
        ],
    },
    "analytics_reporting": {
        "fr": [
            "L'administrateur peut consulter des tableaux de bord statistiques et exporter des rapports.",
            "Le système génère des indicateurs de performance et des bilans mensuels.",
        ],
        "en": [
            "Administrators can view analytics dashboards and export monthly reports.",
            "The application shall generate usage metrics and KPI summaries.",
        ],
    },
    "notifications": {
        "fr": [
            "Le système envoie des notifications automatiques par email et SMS lors des événements clés.",
            "Les utilisateurs reçoivent des alertes en cas de mise à jour de leur dossier.",
        ],
        "en": [
            "The system shall send automated email and push notifications to users.",
            "Users receive real-time alerts when important status changes occur.",
        ],
    },
    "realtime_events": {
        "fr": [
            "L'application traite des flux d'événements IoT ou webhooks en temps réel.",
            "Le système déclenche des traitements asynchrones dès la réception d'un événement.",
        ],
        "en": [
            "The platform ingests real-time telemetry streams and webhook events.",
            "The system shall trigger event-driven workflows upon incoming messages.",
        ],
    },
    "media_storage": {
        "fr": [
            "Les utilisateurs peuvent importer, stocker et prévisualiser des documents PDF et images.",
            "Le système archive des pièces jointes volumineuses dans un espace de stockage dédié.",
        ],
        "en": [
            "Users can upload, store, and preview PDF documents and media files.",
            "The application shall archive uploaded files in object storage.",
        ],
    },
    "admin_panel": {
        "fr": [
            "L'administrateur peut gérer les comptes utilisateurs, les paramètres et la modération.",
            "Le back-office permet de configurer les règles métier et consulter les journaux.",
        ],
        "en": [
            "The administrator can manage user accounts, permissions, and system settings.",
            "A back-office interface allows staff to configure business rules.",
        ],
    },
}

NFR_SIGNALS = {
    "Monolithique": {
        "fr": [
            "Budget limité et équipe réduite de 2 à 4 développeurs avec mise en production rapide (MVP).",
            "Trafic modéré jusqu'à 300 utilisateurs simultanés avec déploiement simple sur serveur unique.",
            "L'application doit être facile à maintenir avec un code unifié et des transactions ACID simples.",
            "Temps de réponse inférieur à 500 ms sans surcharge réseau inter-services.",
            "Application interne pour PME avec un seul serveur et base de données centralisée.",
            "Projet simple à faible complexité opérationnelle et coût d'hébergement réduit.",
        ],
        "en": [
            "Small development team (2-4 developers) with tight budget and fast MVP delivery.",
            "Moderate load up to 300 concurrent users with simple single-server deployment.",
            "The application must maintain strong transactional consistency and low operational complexity.",
            "Response time under 500ms without distributed network overhead.",
            "Internal enterprise tool with low traffic and unified codebase.",
            "Simple monolithic deployment on a single virtual machine with low hosting cost.",
        ],
        "base_scores": {
            "Monolithique": {"cout": 5, "performance": 4, "scalabilite": 2, "securite": 4, "maintenabilite": 4, "complexite_developpement": 5, "disponibilite": 3},
            "Microservices": {"cout": 2, "performance": 3, "scalabilite": 5, "securite": 3, "maintenabilite": 3, "complexite_developpement": 2, "disponibilite": 5},
            "Serverless": {"cout": 4, "performance": 3, "scalabilite": 4, "securite": 3, "maintenabilite": 3, "complexite_developpement": 3, "disponibilite": 4},
        },
        "infra_components": ["cache_redis"],
        "risks": ["low_budget", "rapid_mvp"],
    },
    "Microservices": {
        "fr": [
            "Le système doit supporter plus de 10 000 utilisateurs simultanés avec haute disponibilité 99.99%.",
            "Plusieurs équipes indépendantes doivent déployer chaque module métier séparément sans interruption.",
            "Isolation stricte des données sensibles, chiffrement fort et tolérance aux pannes par domaine.",
            "Scalabilité horizontale granulaire sur les modules critiques de paiement et recherche.",
            "Forte montée en charge prévue avec architecture distribuée et tolérance aux pannes.",
            "Haute disponibilité 24/7 et déploiement indépendant des services via Kubernetes et Docker.",
            "Système critique nécessitant une scalabilité élevée, un découplage des services et une API Gateway.",
        ],
        "en": [
            "The platform must support 10,000+ concurrent users with 99.99% high availability.",
            "Multiple independent teams need autonomous deployments and fault isolation per domain.",
            "Strict security isolation, encryption, and resilient distributed failover are mandatory.",
            "Fine-grained horizontal scaling for high-load search and payment modules.",
            "High availability 24/7 with distributed fault tolerance and independent service scaling.",
            "Large enterprise platform with multiple teams, Kubernetes orchestration, and API Gateway.",
        ],
        "base_scores": {
            "Monolithique": {"cout": 4, "performance": 3, "scalabilite": 2, "securite": 3, "maintenabilite": 2, "complexite_developpement": 4, "disponibilite": 2},
            "Microservices": {"cout": 2, "performance": 4, "scalabilite": 5, "securite": 4, "maintenabilite": 5, "complexite_developpement": 2, "disponibilite": 5},
            "Serverless": {"cout": 3, "performance": 3, "scalabilite": 4, "securite": 3, "maintenabilite": 3, "complexite_developpement": 3, "disponibilite": 4},
        },
        "infra_components": ["api_gateway", "cache_redis", "async_queue", "audit_security"],
        "risks": ["high_concurrency", "strict_security", "distributed_complexity"],
    },
    "Serverless": {
        "fr": [
            "Charge très intermittente avec pics soudains et paiement uniquement à l'exécution (pay-per-use).",
            "Traitement événementiel asynchrone déclenché par webhooks, fichiers importés ou capteurs IoT.",
            "Aucune gestion d'infrastructure serveur souhaitée avec mise à l'échelle automatique à zéro.",
            "Coût d'hébergement minimal hors périodes d'activité avec tolérance aux démarrages à froid.",
            "Facturation à l'usage uniquement et exécution de fonctions cloud sans gérer de serveurs.",
            "Architecture orientée événements avec déclencheurs automatiques et élasticité instantanée.",
        ],
        "en": [
            "Bursty, intermittent traffic with automatic scale-to-zero and pay-per-use pricing.",
            "Event-driven processing triggered by webhooks, file uploads, or scheduled jobs.",
            "Zero server management required with automatic cloud elasticity.",
            "Minimal idle cost while tolerating occasional cold-start latency.",
            "Pay-per-execution cloud functions with event triggers and automatic scaling.",
        ],
        "base_scores": {
            "Monolithique": {"cout": 3, "performance": 4, "scalabilite": 2, "securite": 4, "maintenabilite": 4, "complexite_developpement": 4, "disponibilite": 3},
            "Microservices": {"cout": 2, "performance": 4, "scalabilite": 5, "securite": 4, "maintenabilite": 4, "complexite_developpement": 2, "disponibilite": 5},
            "Serverless": {"cout": 5, "performance": 3, "scalabilite": 5, "securite": 4, "maintenabilite": 4, "complexite_developpement": 4, "disponibilite": 4},
        },
        "infra_components": ["api_gateway", "async_queue"],
        "risks": ["cold_start_risk", "low_budget"],
    },
}

SECURITY_NFR = {
    "fr": "Toutes les données sensibles et mots de passe doivent être chiffrés (HTTPS/TLS, JWT).",
    "en": "All sensitive data and passwords must be encrypted using TLS and strong hashing.",
}


def _jitter_scores(base_scores: dict, rng: random.Random) -> dict:
    """Apply small realistic +/-1 perturbations while keeping relative rankings coherent."""
    jittered = {}
    for arch, criteria in base_scores.items():
        jittered[arch] = {}
        for k, v in criteria.items():
            delta = rng.choice([0, 0, 0, -1, 1])
            jittered[arch][k] = max(1, min(5, v + delta))
    return jittered


def _build_curated_base_samples() -> list[dict]:
    """Create 15 curated base archetypes (5 per architecture) with explicit provenance."""
    archetypes = [
        ("Monolithique", "Gestion scolaire PME", "fr", ["auth", "admin_panel", "analytics_reporting", "media_storage"]),
        ("Monolithique", "Portail clinique locale", "fr", ["auth", "orders_transactions", "notifications", "media_storage"]),
        ("Monolithique", "CRM interne startup", "en", ["auth", "catalog_search", "analytics_reporting", "admin_panel"]),
        ("Monolithique", "Boutique artisanale MVP", "fr", ["auth", "catalog_search", "orders_transactions", "payments"]),
        ("Monolithique", "Library Management System", "en", ["auth", "catalog_search", "notifications", "admin_panel"]),
        ("Microservices", "Plateforme E-Commerce internationale", "fr", ["auth", "catalog_search", "orders_transactions", "payments", "notifications", "analytics_reporting"]),
        ("Microservices", "Système bancaire FinTech", "fr", ["auth", "orders_transactions", "payments", "analytics_reporting", "notifications"]),
        ("Microservices", "Global Streaming Platform", "en", ["auth", "catalog_search", "media_storage", "analytics_reporting", "realtime_events"]),
        ("Microservices", "Multi-tenant Enterprise SaaS", "en", ["auth", "admin_panel", "analytics_reporting", "notifications", "orders_transactions"]),
        ("Microservices", "Logistique & suivi flotte temps réel", "fr", ["auth", "realtime_events", "orders_transactions", "analytics_reporting", "notifications"]),
        ("Serverless", "Pipeline traitement factures PDF", "fr", ["auth", "media_storage", "notifications", "analytics_reporting"]),
        ("Serverless", "Collecte télémétrie IoT intermittente", "fr", ["realtime_events", "analytics_reporting", "notifications"]),
        ("Serverless", "Webhook & Notification Dispatcher", "en", ["realtime_events", "notifications", "admin_panel"]),
        ("Serverless", "Image & Document Thumbnail API", "en", ["auth", "media_storage", "catalog_search"]),
        ("Serverless", "Plateforme sondages événementiels", "fr", ["auth", "analytics_reporting", "notifications", "realtime_events"]),
    ]

    samples = []
    for idx, (arch, domain, lang, domain_comps) in enumerate(archetypes, start=1):
        fr_list = [FR_TEMPLATES[c][lang][0] for c in domain_comps]
        sig = NFR_SIGNALS[arch]
        nfr_list = list(sig[lang][:3])
        if "strict_security" in sig["risks"] or "payments" in domain_comps:
            nfr_list.append(SECURITY_NFR[lang])

        active_comps = sorted(set(domain_comps + sig["infra_components"]))
        if "payments" in domain_comps and "audit_security" not in active_comps:
            active_comps.append("audit_security")

        active_risks = list(sig["risks"])
        if len(nfr_list) < 4:
            active_risks.append("missing_sla")

        samples.append({
            "id": f"curated_{idx:03d}",
            "source_type": "curated_base",
            "domain": domain,
            "language": lang,
            "fr": fr_list,
            "nfr": nfr_list,
            "recommended_architecture": arch,
            "scores": sig["base_scores"],
            "components": [c for c in COMPONENT_TAGS if c in active_comps],
            "risks": [r for r in RISK_TAGS if r in active_risks],
        })
    return samples


def _build_synthetic_samples(count: int = 585, seed: int = 42) -> list[dict]:
    """Generate balanced, diverse synthetic training samples across all 3 architectures."""
    rng = random.Random(seed)
    all_domain_comps = list(FR_TEMPLATES.keys())
    samples = []

    for idx in range(1, count + 1):
        arch = ARCHITECTURES[(idx - 1) % len(ARCHITECTURES)]
        lang = rng.choice(["fr", "en"])
        sig = NFR_SIGNALS[arch]

        # Select 3 to 6 functional components
        if arch == "Serverless":
            must_have = rng.choice(["realtime_events", "media_storage", "notifications"])
            others = rng.sample([c for c in all_domain_comps if c != must_have], k=rng.randint(2, 3))
            chosen_comps = [must_have] + others
        elif arch == "Microservices":
            chosen_comps = rng.sample(all_domain_comps, k=rng.randint(4, 6))
        else:
            chosen_comps = rng.sample([c for c in all_domain_comps if c != "realtime_events"], k=rng.randint(2, 4))

        fr_list = [rng.choice(FR_TEMPLATES[c][lang]) for c in chosen_comps]

        # Select 2 to 4 NFRs matching the target architecture
        nfr_count = rng.randint(2, 4)
        nfr_list = rng.sample(sig[lang], k=min(nfr_count, len(sig[lang])))
        include_sec = rng.random() < 0.65
        if include_sec:
            nfr_list.append(SECURITY_NFR[lang])

        active_comps = set(chosen_comps)
        for infra in sig["infra_components"]:
            if rng.random() < 0.85:
                active_comps.add(infra)
        if include_sec:
            active_comps.add("audit_security")

        active_risks = set(sig["risks"])
        if include_sec:
            active_risks.add("strict_security")
        if rng.random() < 0.35:
            active_risks.add("missing_budget")
        if rng.random() < 0.30:
            active_risks.add("missing_team_size")

        samples.append({
            "id": f"synth_{idx:04d}",
            "source_type": "synthetic_augmented",
            "domain": f"Synth_{arch}_{lang}",
            "language": lang,
            "fr": fr_list,
            "nfr": nfr_list,
            "recommended_architecture": arch,
            "scores": _jitter_scores(sig["base_scores"], rng),
            "components": [c for c in COMPONENT_TAGS if c in active_comps],
            "risks": [r for r in RISK_TAGS if r in active_risks],
        })

    return samples


def _load_real_fr_nfr_from_excel(excel_path: str = "dataset/FR_NFR_Dataset.xlsx") -> tuple[list[str], list[str]]:
    """Load real FR and NFR requirement texts from FR_NFR_Dataset.xlsx."""
    if not os.path.exists(excel_path):
        return [], []
    df = pd.read_excel(excel_path).dropna(subset=["Requirement Text", "Type"])
    df["Requirement Text"] = df["Requirement Text"].astype(str).str.strip()
    df["Type"] = df["Type"].astype(str).str.strip()
    df = df[df["Requirement Text"].str.len() >= 15]
    real_fr = df[df["Type"] == "FR"]["Requirement Text"].tolist()
    real_nfr = df[df["Type"] == "NFR"]["Requirement Text"].tolist()
    return real_fr, real_nfr


def _infer_components_from_text(texts: list[str]) -> set[str]:
    """Detect domain component tags from real requirement texts."""
    joined = " ".join(texts).lower()
    mapping = {
        "auth": ("login", "password", "account", "user", "role", "auth", "permission", "access"),
        "catalog_search": ("search", "filter", "catalog", "product", "list", "browse"),
        "orders_transactions": ("order", "cart", "checkout", "invoice", "transaction", "purchase"),
        "payments": ("pay", "payment", "credit", "card", "billing", "refund"),
        "analytics_reporting": ("report", "statistic", "analytics", "dashboard", "export", "metric"),
        "notifications": ("notify", "notification", "email", "sms", "alert", "message"),
        "realtime_events": ("real-time", "realtime", "stream", "event", "webhook", "sensor", "telemetry"),
        "media_storage": ("file", "upload", "pdf", "image", "document", "video", "photo", "storage"),
        "admin_panel": ("admin", "administrator", "manage", "config", "setting"),
    }
    found = set()
    for comp, keywords in mapping.items():
        if any(kw in joined for kw in keywords):
            found.add(comp)
    return found


def _build_excel_grounded_samples(
    real_fr: list[str],
    real_nfr: list[str],
    count: int = 300,
    seed: int = 42,
) -> list[dict]:
    """Create training samples grounded in real requirements from FR_NFR_Dataset.xlsx."""
    if not real_fr or not real_nfr:
        return []
    rng = random.Random(seed + 100)
    samples = []

    for idx in range(1, count + 1):
        arch = ARCHITECTURES[(idx - 1) % len(ARCHITECTURES)]
        sig = NFR_SIGNALS[arch]

        sampled_fr = rng.sample(real_fr, k=min(rng.randint(3, 5), len(real_fr)))
        sampled_real_nfr = rng.sample(real_nfr, k=min(rng.randint(2, 3), len(real_nfr)))
        arch_cue_nfr = rng.sample(sig["en"], k=2)
        nfr_list = sampled_real_nfr + arch_cue_nfr

        detected_comps = _infer_components_from_text(sampled_fr)
        if not detected_comps:
            detected_comps = {"auth", "admin_panel"}
        for infra in sig["infra_components"]:
            if rng.random() < 0.85:
                detected_comps.add(infra)
        if any(w in " ".join(nfr_list).lower() for w in ("encrypt", "security", "password", "tls", "ssl")):
            detected_comps.add("audit_security")

        active_risks = set(sig["risks"])
        if "audit_security" in detected_comps:
            active_risks.add("strict_security")
        if rng.random() < 0.30:
            active_risks.add("missing_budget")

        samples.append({
            "id": f"excel_{idx:04d}",
            "source_type": "real_fr_nfr_dataset_grounded",
            "domain": f"FR_NFR_Excel_{arch}",
            "language": "en",
            "fr": sampled_fr,
            "nfr": nfr_list,
            "recommended_architecture": arch,
            "scores": _jitter_scores(sig["base_scores"], rng),
            "components": [c for c in COMPONENT_TAGS if c in detected_comps],
            "risks": [r for r in RISK_TAGS if r in active_risks],
        })
    return samples


def prepare_and_split_dataset(output_dir: str = "datasets", seed: int = 42) -> dict:
    """Build full dataset, perform stratified 70/15/15 split, and save JSON files."""
    os.makedirs(output_dir, exist_ok=True)
    rng = random.Random(seed)

    curated = _build_curated_base_samples()
    real_fr, real_nfr = _load_real_fr_nfr_from_excel()
    excel_grounded = _build_excel_grounded_samples(real_fr, real_nfr, count=300, seed=seed)
    synth_count = 600 - len(curated) - len(excel_grounded)
    synthetic = _build_synthetic_samples(count=max(0, synth_count), seed=seed)
    full_data = curated + excel_grounded + synthetic

    # Stratified split by recommended_architecture
    by_arch: dict[str, list[dict]] = {arch: [] for arch in ARCHITECTURES}
    for item in full_data:
        by_arch[item["recommended_architecture"]].append(item)

    train_set, val_set, test_set = [], [], []
    for arch, items in by_arch.items():
        rng.shuffle(items)
        n = len(items)
        n_train = int(0.70 * n)
        n_val = int(0.15 * n)
        train_set.extend(items[:n_train])
        val_set.extend(items[n_train:n_train + n_val])
        test_set.extend(items[n_train + n_val:])

    rng.shuffle(train_set)
    rng.shuffle(val_set)
    rng.shuffle(test_set)

    metadata = {
        "dataset_name": "Software Architecture Decision & Diagram Dataset",
        "total_samples": len(full_data),
        "curated_base_samples": len(curated),
        "real_excel_grounded_samples": len(excel_grounded),
        "synthetic_augmented_samples": len(synthetic),
        "splits": {
            "train": len(train_set),
            "validation": len(val_set),
            "test": len(test_set),
        },
        "class_distribution": dict(Counter(x["recommended_architecture"] for x in full_data)),
        "criteria": CRITERIA_KEYS,
        "component_tags": COMPONENT_TAGS,
        "risk_tags": RISK_TAGS,
        "provenance_note": (
            f"{len(curated)} curated base archetypes + {len(excel_grounded)} samples grounded directly "
            f"in real requirements from dataset/FR_NFR_Dataset.xlsx + {len(synthetic)} controlled bilingual (FR/EN) synthetic variations."
        ),
    }

    with open(os.path.join(output_dir, "architecture_dataset.json"), "w", encoding="utf-8") as f:
        json.dump({"metadata": metadata, "samples": full_data}, f, ensure_ascii=False, indent=2)
    with open(os.path.join(output_dir, "train.json"), "w", encoding="utf-8") as f:
        json.dump(train_set, f, ensure_ascii=False, indent=2)
    with open(os.path.join(output_dir, "validation.json"), "w", encoding="utf-8") as f:
        json.dump(val_set, f, ensure_ascii=False, indent=2)
    with open(os.path.join(output_dir, "test.json"), "w", encoding="utf-8") as f:
        json.dump(test_set, f, ensure_ascii=False, indent=2)

    return metadata


if __name__ == "__main__":
    meta = prepare_and_split_dataset()
    print("Dataset prepared successfully:")
    print(json.dumps(meta, ensure_ascii=False, indent=2))
