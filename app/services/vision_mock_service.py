from pathlib import Path


def _guess_pet_type(name: str, detected_pet: bool, quality_score: int) -> str:
    if "cat" in name:
        return "cat"
    if "dog" in name:
        return "dog"

    # MVP mock rule: if a pet is detected and quality is acceptable,
    # fallback to a stable pet type to keep the main flow running.
    if detected_pet and quality_score >= 45:
        return "dog"
    return "unknown"


def analyze_media(file_path: Path, media_type: str) -> dict:
    name = file_path.name.lower()
    size = file_path.stat().st_size

    if media_type == "image":
        quality_score = max(30, min(95, int(size / 1024 / 8 + 40)))
    else:
        quality_score = max(30, min(95, int(size / 1024 / 20 + 35)))

    detected_pet = ("cat" in name or "dog" in name or "pet" in name) or size >= 50 * 1024
    pet_type = _guess_pet_type(name, detected_pet, quality_score)
    tips: list[str] = []

    if not detected_pet:
        tips.append("No clear pet subject detected. Please try another file.")
    elif pet_type == "unknown":
        tips.append("Pet type is unclear. Try a closer cat/dog shot.")
    elif "cat" not in name and "dog" not in name:
        tips.append("Pet type auto-assigned by mock fallback rule.")
    if quality_score < 50:
        tips.append("Media quality is low. Please upload a clearer file.")

    valid = detected_pet and quality_score >= 45 and pet_type in {"cat", "dog"}
    if valid:
        tips.append("Media is valid for generation.")

    return {
        "detectedPet": detected_pet,
        "petType": pet_type,
        "qualityScore": quality_score,
        "valid": valid,
        "tips": tips,
    }
