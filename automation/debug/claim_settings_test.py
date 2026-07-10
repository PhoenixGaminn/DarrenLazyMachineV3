from scripts.config_loader import load_settings


def main():
    settings = load_settings()
    claim_defaults = settings["claim_defaults"]

    print("Modifier A:", claim_defaults["modifier_a"])
    print("Units:", claim_defaults["units"])
    print("Place of Service:", claim_defaults["place_of_service"])


if __name__ == "__main__":
    main()