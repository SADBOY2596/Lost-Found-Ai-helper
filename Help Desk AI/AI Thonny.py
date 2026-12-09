import json
import os
import re

DATA_FILE = "lost_and_found.json"

CATEGORIES = {
    "jewelry": ["ring", "necklace", "bracelet", "earring", "jewelry", "jewlery", "watch", "chain", "gold", "silver"],
    "electronics": ["phone", "iphone", "airpods", "earbuds", "laptop", "chromebook", "charger", "ipad", "calculator", "headphones"],
    "clothing": ["hoodie", "jacket", "sweatshirt", "shirt", "hat", "cap", "shoe", "shoes", "gloves", "scarf"],
    "drinkware": ["bottle", "hydroflask", "stanley", "yeti", "cup", "tumbler", "thermos"],
    "bags & books": ["backpack", "bag", "lunchbox", "binder", "notebook", "book", "textbook", "folder", "wallet", "keys"],
}

COLORS = ["black", "white", "gray", "grey", "red", "blue", "green", "yellow", "gold", "golden", "silver", "pink", "purple", "orange", "brown"]


def load_items() -> list[dict]:
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_items(items: list[dict]) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)


def extract_details(notes: str) -> dict:
    words = set(re.findall(r"[a-z0-9]+", notes.lower()))

    category = "other"
    for cat, keywords in CATEGORIES.items():
        if words.intersection(keywords):
            category = cat
            break

    found_colors = [c for c in COLORS if c in words]
    color = ", ".join(found_colors) if found_colors else "unspecified"
    title = notes.strip().title() if notes.strip() else "Unnamed Item"

    return {
        "title": title,
        "category": category,
        "color": color,
        "description": notes.strip(),
        "keywords": sorted(words),
    }


def find_matches(new_item: dict, candidates: list[dict]) -> list[tuple[dict, int, list[str]]]:
    matches = []
    new_words = set(new_item.get("keywords", []))

    for cand in candidates:
        reasons = []
        score = 0

        if cand["category"] != "other" and cand["category"] == new_item["category"]:
            score += 2
            reasons.append(f"same category ({cand['category']})")

        if cand["color"] != "unspecified" and cand["color"] == new_item["color"]:
            score += 2
            reasons.append(f"same color ({cand['color']})")

        if cand["location"].lower() == new_item["location"].lower():
            score += 1
            reasons.append(f"same location ({cand['location']})")

        shared = new_words.intersection(cand.get("keywords", []))
        if shared:
            score += len(shared)
            reasons.append(f"matching words: {', '.join(sorted(shared))}")

        if score >= 2:
            matches.append((cand, score, reasons))

    matches.sort(key=lambda x: x[1], reverse=True)
    return matches


def report_item(status: str) -> None:
    items = load_items()
    location = input("Where was it lost/found? (e.g., Gym, Library): ").strip()
    notes = input("Describe the item (color, brand, stickers, etc.): ").strip()

    details = extract_details(notes)
    next_id = max([item["id"] for item in items], default=0) + 1

    new_record = {
        "id": next_id,
        "status": status,
        "title": details["title"],
        "category": details["category"],
        "color": details["color"],
        "location": location,
        "description": details["description"],
        "keywords": details["keywords"],
    }

    opposite = "found" if status == "lost" else "lost"
    candidates = [item for item in items if item["status"] == opposite]
    matches = find_matches(new_record, candidates)

    items.append(new_record)
    save_items(items)

    print(f"\nSaved #{new_record['id']} [{status.upper()}]: {new_record['title']} | Category: {new_record['category']} | Color: {new_record['color']}")

    if matches:
        print("\nPossible Matches Found:")
        for cand, score, reasons in matches:
            print(f" - Item #{cand['id']} ({cand['title']} in {cand['location']}): {', '.join(reasons)}")
    else:
        print("\nNo matching items found yet.")


def list_items() -> None:
    items = load_items()
    if not items:
        print("\nNo items recorded yet.")
        return
    print("\n--- Current Lost & Found Log ---")
    for item in items:
        print(
            f"#{item['id']} [{item['status'].upper()}] {item['title']} | "
            f"Category: {item['category']} | Color: {item['color']} | Location: {item['location']}"
        )


def main() -> None:
    while True:
        print("\n=== School Lost & Found Helper ===")
        print("1. Report a LOST item")
        print("2. Report a FOUND item")
        print("3. View all logged items")
        print("4. Exit")
        choice = input("Choose an option (1-4): ").strip()

        if choice == "1":
            report_item("lost")
        elif choice == "2":
            report_item("found")
        elif choice == "3":
            list_items()
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Please enter 1, 2, 3, or 4.")


if __name__ == "__main__":
    main()
