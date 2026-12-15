import json
from training.prepare_dataset import prepare_and_split_dataset
from models.custom_ai.trainer import run_training
from models.custom_ai.evaluator import evaluate_on_test


def main():
    print("1/3 Préparation du dataset...")
    meta = prepare_and_split_dataset()
    print(f"Dataset prêt : {meta['total_samples']} exemples ({meta['splits']})")

    print("\n2/3 Entraînement du modèle PyTorch from scratch (ArchTransformerNet)...")
    train_summary = run_training()
    print(
        f"Entraînement terminé en {train_summary['training_time_seconds']}s | "
        f"Paramètres : {train_summary['total_parameters']:,} | "
        f"Meilleure époque : {train_summary['best_epoch']} (val_loss={train_summary['best_val_loss']})"
    )

    print("\n3/3 Évaluation sur le jeu de test...")
    eval_report = evaluate_on_test()
    print(json.dumps(eval_report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
