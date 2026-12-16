from backend.services.classifier_service import classify_requirement


def main():
    examples = [
        "The system shall allow users to create an account.",
        "The application shall respond to requests within two seconds.",
        "The user shall be able to reset their password.",
        "The system shall ensure data confidentiality.",
    ]

    print("\n===== TEST DU CLASSIFICATEUR FR/NFR =====")

    for text in examples:
        result = classify_requirement(text)

        print("\nExigence :", result["requirement"])
        print("Classe :", result["classification"])
        print("Description :", result["description"])
        print("Confiance :", result["confidence"])
        print("Probabilités :", result["probabilities"])


if __name__ == "__main__":
    main()
