#!/usr/bin/env python3
"""Aide à la décision « répondre ou non » à un appel d'offres de travaux.

Score indicatif sur 100 : il sert à cadrer la discussion, la décision appartient à la direction.
Bibliothèque standard uniquement.

Exemples :
  python go_no_go.py --input fiche_go_no_go.json --format markdown
  python go_no_go.py --exemple
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Chaque facteur est noté de 0 (défavorable) à 4 (très favorable). Poids sur 100.
FACTEURS = {
    "coeur_de_metier": (15, "Le lot correspond à notre cœur de métier et à nos qualifications"),
    "references_comparables": (20, "Références comparables récentes (nature, montant, type d'acheteur)"),
    "conformite_exigences": (15, "Part des exigences obligatoires couvertes (FORT)"),
    "charge_disponible": (15, "Équipes, encadrement et matériel disponibles sur la période"),
    "connaissance_acheteur": (10, "Connaissance de l'acheteur / du maître d'œuvre"),
    "concurrence": (10, "Niveau de concurrence attendu (4 = faible)"),
    "rentabilite": (10, "Marge attendue au prix probable du marché"),
    "delai_preparation": (5, "Temps disponible pour préparer une offre soignée"),
}
SEUIL_REPONDRE = 60
SEUIL_GROUPEMENT = 45

EXEMPLE = {
    "nom_ao": "Exemple - Lot 02 Gros oeuvre",
    "eliminatoire_non_couvert": False,
    "visite_obligatoire_faite": True,
    "notes": {
        "coeur_de_metier": 4, "references_comparables": 3, "conformite_exigences": 3,
        "charge_disponible": 2, "connaissance_acheteur": 1, "concurrence": 2,
        "rentabilite": 2, "delai_preparation": 3,
    },
    "commentaires": {"charge_disponible": "Deux chantiers se terminent en mars"},
}


def evaluer(d: dict) -> dict:
    notes = d.get("notes", {})
    detail, total = [], 0.0
    for cle, (poids, libelle) in FACTEURS.items():
        n = notes.get(cle)
        if n is None:
            detail.append({"facteur": libelle, "note": None, "points": 0, "poids": poids, "remarque": "NON RENSEIGNÉ"})
            continue
        n = max(0, min(4, float(n)))
        pts = poids * n / 4
        total += pts
        detail.append({"facteur": libelle, "note": n, "points": round(pts, 1), "poids": poids,
                       "remarque": d.get("commentaires", {}).get(cle, "")})

    bloquants = []
    if d.get("eliminatoire_non_couvert"):
        bloquants.append("Une exigence éliminatoire n'est pas couverte")
    if d.get("visite_obligatoire_faite") is False:
        bloquants.append("Visite obligatoire non faite")

    if bloquants:
        verdict = "NE PAS RÉPONDRE (tant que les points bloquants ne sont pas levés)"
    elif total >= SEUIL_REPONDRE:
        verdict = "RÉPONDRE"
    elif total >= SEUIL_GROUPEMENT:
        verdict = "RÉPONDRE EN GROUPEMENT OU AVEC SOUS-TRAITANCE, ou combler les faiblesses avant"
    else:
        verdict = "NE PAS RÉPONDRE"

    faibles = sorted((x for x in detail if x["note"] is not None and x["note"] <= 1), key=lambda x: -x["poids"])
    manquants = [x["facteur"] for x in detail if x["note"] is None]
    return {"nom_ao": d.get("nom_ao", ""), "score": round(total, 1), "verdict": verdict, "bloquants": bloquants,
            "points_faibles": [x["facteur"] for x in faibles], "non_renseignes": manquants, "detail": detail,
            "avertissement": "Score indicatif : il cadre la discussion, la direction décide."}


def en_markdown(r: dict) -> str:
    o = [f"# Décision de réponse — {r['nom_ao']}", "", f"**Score : {r['score']:g} / 100**", "", f"**Verdict proposé : {r['verdict']}**", "",
         f"> {r['avertissement']}", ""]
    if r["bloquants"]:
        o += ["## Points bloquants", ""] + [f"- {b}" for b in r["bloquants"]] + [""]
    if r["points_faibles"]:
        o += ["## Points faibles à traiter", ""] + [f"- {f}" for f in r["points_faibles"]] + [""]
    if r["non_renseignes"]:
        o += ["## À renseigner", ""] + [f"- {f}" for f in r["non_renseignes"]] + [""]
    o += ["## Détail", "", "| Facteur | Note /4 | Points | Poids | Remarque |", "|---|---|---|---|---|"]
    for x in r["detail"]:
        note = "—" if x["note"] is None else f"{x['note']:g}"
        o.append(f"| {x['facteur']} | {note} | {x['points']:g} | {x['poids']} | {x['remarque']} |")
    return "\n".join(o) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Aide à la décision de réponse à un appel d'offres de travaux.")
    ap.add_argument("--input", help="Fiche JSON (voir assets/fiche_go_no_go.json)")
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    ap.add_argument("--exemple", action="store_true")
    a = ap.parse_args()
    if a.exemple:
        d = EXEMPLE
    elif a.input:
        d = json.loads(Path(a.input).read_text(encoding="utf-8"))
    else:
        ap.error("donner --input FICHIER ou --exemple")
    r = evaluer(d)
    sys.stdout.write(json.dumps(r, ensure_ascii=False, indent=2) + "\n" if a.format == "json" else en_markdown(r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
