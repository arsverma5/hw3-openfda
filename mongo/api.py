# Contributions: Arshia and Shireen worked on this file together, we coded all methods together

from pymongo import MongoClient
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

client = MongoClient("mongodb://localhost:27017/")
db = client["fda_db"]
collection = db["adverse_events"]


def get_serious_report_count() -> int:
    """
    Returns the total number of adverse event reports marked as serious
    """
    return collection.count_documents({"serious": "1"})


def get_top_reactions(n: int = 10) -> list[dict]:
    """
    Returns the top N most frequently reported adverse reactions
    across all reports in the dataset

    Args:
        n: Number of top reactions to return (default 10)

    Returns:
        List of dicts with 'reaction' and 'count' keys
    """
    pipeline = [
        {"$unwind": "$patient.reaction"},
        {"$group": {"_id": "$patient.reaction.reactionmeddrapt", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": n}
    ]
    results = collection.aggregate(pipeline)
    return [{"reaction": r["_id"], "count": r["count"]} for r in results]


def get_reports_by_drug(drug_name: str) -> list[dict]:
    """
    Returns all adverse event reports involving a specific drug

    Args:
        drug_name: Drug name to search for (e.g. "IBUPROFEN"), case-sensitive

    Returns:
        List of dicts with safetyreportid, receivedate, and reactions
    """
    cursor = collection.find(
        {"patient.drug.medicinalproduct": drug_name},
        {"safetyreportid": 1, "receivedate": 1, "patient.reaction": 1, "_id": 0}
    )
    results = []
    for doc in cursor:
        reactions = [r.get("reactionmeddrapt", "") for r in doc.get("patient", {}).get("reaction", [])]
        results.append({
            "safetyreportid": doc.get("safetyreportid"),
            "receivedate": doc.get("receivedate"),
            "reactions": reactions
        })
    return results


def get_avg_age_by_sex() -> list[dict]:
    """
    Returns the average patient age at time of adverse event, grouped by sex

    Returns:
        List of dicts with 'sex' (Male/Female/Unknown) and 'avg_age'
    """
    sex_labels = {"1": "Male", "2": "Female", "0": "Unknown"}
    pipeline = [
        {"$match": {"patient.patientonsetage": {"$exists": True}}},
        {"$group": {
            "_id": "$patient.patientsex",
            "avg_age": {"$avg": {"$toDouble": "$patient.patientonsetage"}}
        }},
        {"$sort": {"_id": 1}}
    ]
    results = collection.aggregate(pipeline)
    return [
        {"sex": sex_labels.get(r["_id"], "Not Reported"), "avg_age": round(r["avg_age"], 1)}
        for r in results if r["_id"] is not None
    ]


def get_top_reactions_by_sex(n: int = 8) -> dict:
    """
    Returns the top N reactions for male and female patients separately
    This is the basis for the extended abstract visualization

    Args:
        n: Number of top reactions per sex group (default 8)

    Returns:
        Dict with keys 'Male' and 'Female', each containing a list of
        dicts with 'reaction' and 'count'
    """
    sex_map = {"1": "Male", "2": "Female"}
    output = {}
    for code, label in sex_map.items():
        pipeline = [
            {"$match": {"patient.patientsex": code}},
            {"$unwind": "$patient.reaction"},
            {"$group": {"_id": "$patient.reaction.reactionmeddrapt", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
            {"$limit": n}
        ]
        results = list(collection.aggregate(pipeline))
        output[label] = [{"reaction": r["_id"], "count": r["count"]} for r in results]
    return output



def plot_reactions_by_sex():
    """
    Generates a side-by-side horizontal bar chart comparing the top adverse
    reactions reported by male vs female patients
    Saves to mongo/reactions_by_sex.png and displays inline
    """
    data = get_top_reactions_by_sex(n=8)

    male_reactions   = [d["reaction"] for d in data["Male"]]
    male_counts      = [d["count"]    for d in data["Male"]]
    female_reactions = [d["reaction"] for d in data["Female"]]
    female_counts    = [d["count"]    for d in data["Female"]]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))
    fig.suptitle(
        "Top Adverse Reactions by Patient Sex\nFDA Adverse Event Reporting System (FAERS)",
        fontsize=14, fontweight="bold", y=1.01
    )

    # male chart
    bars1 = ax1.barh(male_reactions[::-1], male_counts[::-1], color="#4C72B0", edgecolor="white")
    ax1.set_title("Male Patients", fontsize=12, fontweight="bold", color="#4C72B0")
    ax1.set_xlabel("Number of Reports")
    ax1.bar_label(bars1, padding=3, fontsize=9)
    ax1.set_xlim(0, max(male_counts) * 1.2)
    ax1.spines[["top", "right"]].set_visible(False)

    # female chart
    bars2 = ax2.barh(female_reactions[::-1], female_counts[::-1], color="#DD8452", edgecolor="white")
    ax2.set_title("Female Patients", fontsize=12, fontweight="bold", color="#DD8452")
    ax2.set_xlabel("Number of Reports")
    ax2.bar_label(bars2, padding=3, fontsize=9)
    ax2.set_xlim(0, max(female_counts) * 1.2)
    ax2.spines[["top", "right"]].set_visible(False)

    plt.tight_layout()
    plt.savefig("mongo/reactions_by_sex.png", dpi=150, bbox_inches="tight")
    plt.show()
    print("Chart saved to mongo/reactions_by_sex.png")


if __name__ == "__main__":
    print("FDA Adverse Events API Demo\n")

    print(f"1. Serious report count: {get_serious_report_count()}\n")

    print("2. Top 10 reactions:")
    for r in get_top_reactions(10):
        print(f"   {r['reaction']:<35} {r['count']}")

    print("\n3. Reports involving ACETAMINOPHEN:")
    reports = get_reports_by_drug("ACETAMINOPHEN")
    for r in reports[:3]:
        print(f"   ID: {r['safetyreportid']} | Date: {r['receivedate']} | Reactions: {', '.join(r['reactions'][:3])}")

    print("\n4. Average age by sex:")
    for s in get_avg_age_by_sex():
        print(f"   {s['sex']:<10} avg age: {s['avg_age']}")

    plot_reactions_by_sex()