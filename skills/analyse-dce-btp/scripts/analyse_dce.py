#!/usr/bin/env python3
"""Repérage des exigences, critères, pièces et dates dans un DCE de BTP (texte français).

Repérage par mots-clés : il complète la lecture humaine du RC, il ne la remplace pas.
Bibliothèque standard uniquement.

Exemples :
  python analyse_dce.py --input rc.txt --format markdown
  python analyse_dce.py --input rc.txt --format json
  python analyse_dce.py --exemple --format markdown
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

EXEMPLE = """REGLEMENT DE LA CONSULTATION
Article 1 - Objet de la consultation
Travaux de réhabilitation du groupe scolaire Jean Moulin. Lot 02 : Gros oeuvre - Maçonnerie.
Article 4 - Visite du site
Une visite du site est obligatoire. Elle aura lieu le 12 janvier 2027 à 10h. Une attestation de visite sera remise et devra être jointe à l'offre, à peine d'irrecevabilité.
Article 5 - Contenu du dossier
Le candidat devra fournir le DC1, le DC2 ou le DUME, les attestations d'assurance et le Kbis.
L'offre comprendra l'acte d'engagement, la DPGF complétée et le mémoire technique.
Les variantes ne sont pas autorisées. Le candidat peut proposer une prestation supplémentaire éventuelle (PSE 1).
Article 6 - Délai de validité des offres
Le délai de validité des offres est fixé à 120 jours.
Article 7 - Jugement des offres
Prix des prestations : 40 %
Valeur technique : 60 %, appréciée au vu du mémoire technique selon les sous-critères suivants :
- Méthodologie et organisation du chantier : 25 points
- Moyens humains et matériels affectés : 15 points
- Gestion des nuisances en site occupé et sécurité : 10 points
- Démarche environnementale et gestion des déchets : 10 points
Le mémoire ne devra pas dépasser 20 pages.
Article 8 - Date limite
Les offres devront être remises avant le 26 janvier 2027 à 12h00 sur la plateforme.
"""

OBLIGATOIRE = [
    r"\bobligatoire(s|ment)?\b", r"\bdoi(t|vent)\b", r"\bdevr(a|ont)\b", r"\bimp[ée]rativement\b",
    r"\b[àa] peine d", r"\bsous peine d", r"\best tenue?s? de\b", r"\bsont tenus? de\b",
    r"\bexig[ée]e?s?\b", r"\bne (sera|seront) pas (accept|admis|recevable)", r"\birrecevab",
    r"\birr[ée]guli[èe]re?s?\b", r"\b[ée]limin", r"\bproduire\b", r"\bfournir\b",
]
NOTEE = [
    r"\bcrit[èe]res?\b", r"\bsous-crit[èe]res?\b", r"\bpond[ée]ration\b", r"\bpond[ée]r[ée]",
    r"\bnot[ée]e?s?\b", r"\bappr[ée]ci[ée]e?s?\b", r"\b[ée]valu[ée]e?s?\b", r"\bvaleur technique\b",
    r"\d+\s*(%|points?|pts)(?!\w)",
]
FACULTATIVE = [
    r"\bpeu(t|vent)\b", r"\bpourr(a|ont)\b", r"\bfacultati(f|ve)s?\b", r"\bsouhait[ée]",
    r"\bvariantes? (sont |est )?autoris", r"\b[àa] titre indicatif\b", r"\bPSE\b",
    r"\bprestations? suppl[ée]mentaires?",
]

PIECES = {
    "DUME": r"\bDUME\b", "DC1": r"\bDC ?1\b", "DC2": r"\bDC ?2\b", "DC4 (sous-traitance)": r"\bDC ?4\b",
    "Acte d'engagement / ATTRI1": r"acte d.engagement|\bATTRI ?1\b", "Mémoire technique": r"m[ée]moire technique",
    "DPGF": r"\bDPGF\b", "BPU": r"\bBPU\b", "DQE": r"\bDQE\b", "Planning": r"\bplanning\b",
    "Attestations d'assurance": r"attestations? d.assurance|responsabilit[ée] civile|d[ée]cennale",
    "Kbis": r"\bK-?bis\b", "Attestation de visite": r"attestation de visite",
    "Qualifications (Qualibat, etc.)": r"\bqualibat\b|\bqualifications? professionnelles?",
    "Certificats (ISO, MASE…)": r"\bISO ?\d{4,5}\b|\bMASE\b",
    "Références / attestations de bonne exécution": r"r[ée]f[ée]rences?|bonne ex[ée]cution|certificats? de capacit",
    "Moyens humains et matériels": r"moyens? (humains|mat[ée]riels)|effectifs?",
    "Échantillons / fiches techniques": r"[ée]chantillons?|fiches? techniques?|\bFT\b",
    "SOGED / gestion des déchets": r"\bSOGED\b|gestion des d[ée]chets",
    "PAQ / PPSPS": r"\bPAQ\b|plan d.assurance qualit|\bPPSPS\b",
}

DATE = r"(\d{1,2}(?:er)?\s+(?:janvier|f[ée]vrier|mars|avril|mai|juin|juillet|ao[ûu]t|septembre|octobre|novembre|d[ée]cembre)\s+\d{4}|\d{1,2}/\d{1,2}/\d{2,4})"
INFOS = {
    "Date limite de remise": rf"(date limite|remises? (avant|au plus tard)|r[ée]ception des offres).{{0,80}}?{DATE}(.{{0,15}}\d{{1,2}}\s*h\s*\d{{0,2}})?",
    "Visite": r"visite[^.\n]{0,60}(obligatoire|facultative|aura lieu|conseill)[^\n]{0,120}",
    "Délai de validité des offres": r"validit[ée] des offres[^.\n]{0,80}?(\d+)\s*jours",
    "Délai / durée d'exécution": r"(d[ée]lai|dur[ée]e) (global |d.)?ex[ée]cution[^.\n]{0,80}?(\d+)\s*(mois|semaines|jours)",
    "Variantes": r"variantes?[^.\n]{0,100}",
    "Limite de pages": r"(ne (devra|doit) pas d[ée]passer|maximum|limit[ée] [àa])[^.\n]{0,40}?(\d+)\s*pages",
    "Lot(s)": r"\blot\s*n?°?\s*\d+[^.\n]{0,80}",
}

CRITERE_LIGNE = re.compile(
    r"^[\s\-•*–\d.)]*([A-ZÉÈÀÂÎÔÛa-zéèêàâîôûç' /,\-()]{3,120}?)\s*[:\-–(]\s*(?:sur\s*)?(\d{1,3}(?:[.,]\d+)?)\s*(%|points?|pts)(?!\w)",
    re.IGNORECASE,
)
TITRE = re.compile(r"^\s*(article|chapitre|section|titre)\s+[\dIVX]+[^\n]*|^\s*\d+(\.\d+)*\s*[-–.)]\s+[A-ZÉ][^\n]{2,90}$", re.IGNORECASE)


def sans_accents(t: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", t) if unicodedata.category(c) != "Mn")


def phrases(texte: str) -> list[tuple[str, str]]:
    """Découpe en phrases en gardant la section courante."""
    out, section = [], "Début du document"
    for ligne in texte.splitlines():
        l = ligne.strip()
        if not l:
            continue
        if TITRE.match(l):
            section = l[:100]
            continue
        for p in re.split(r"(?<=[.;!?])\s+(?=[A-ZÉÈÀ0-9\-•])", l):
            p = p.strip()
            if len(p) > 12:
                out.append((section, p))
    return out


def classer(p: str) -> str | None:
    if any(re.search(r, p, re.IGNORECASE) for r in OBLIGATOIRE):
        return "OBLIGATOIRE"
    if any(re.search(r, p, re.IGNORECASE) for r in NOTEE):
        return "NOTÉE"
    if any(re.search(r, p, re.IGNORECASE) for r in FACULTATIVE):
        return "FACULTATIVE"
    return None


def analyser(texte: str) -> dict:
    exigences = []
    for section, p in phrases(texte):
        c = classer(p)
        if c:
            exigences.append({"type": c, "section": section, "texte": p})

    criteres, vus = [], set()
    for ligne in texte.splitlines():
        m = CRITERE_LIGNE.match(ligne)
        if m:
            nom = m.group(1).strip(" -:")
            cle = sans_accents(nom.lower())
            if cle in vus or len(nom) < 3:
                continue
            vus.add(cle)
            criteres.append({"critere": nom, "poids": float(m.group(2).replace(",", ".")), "unite": "%" if m.group(3) == "%" else "points"})

    pieces = [nom for nom, rx in PIECES.items() if re.search(rx, texte, re.IGNORECASE)]

    infos = {}
    for nom, rx in INFOS.items():
        m = re.search(rx, texte, re.IGNORECASE)
        if m:
            infos[nom] = re.sub(r"\s+", " ", m.group(0)).strip()

    eliminatoires = [e for e in exigences if re.search(r"peine d|irrecevab|irr[ée]guli|[ée]limin|ne (sera|seront) pas", e["texte"], re.IGNORECASE)]
    visite_oblig = bool(re.search(r"visite[^.\n]{0,60}obligatoire|obligatoire[^.\n]{0,60}visite", texte, re.IGNORECASE))

    compte = {k: sum(1 for e in exigences if e["type"] == k) for k in ("OBLIGATOIRE", "NOTÉE", "FACULTATIVE")}
    return {
        "informations_cles": infos,
        "visite_obligatoire": visite_oblig,
        "criteres": criteres,
        "pieces_mentionnees": pieces,
        "points_eliminatoires": eliminatoires,
        "exigences": exigences,
        "compte": compte,
        "avertissement": "Repérage automatique par mots-clés : relire le RC et compléter (tableaux, annexes, scans).",
    }


def en_markdown(r: dict) -> str:
    o = ["# Analyse du DCE", "", f"> {r['avertissement']}", "", "## Informations clés", ""]
    if r["informations_cles"]:
        o += [f"- **{k}** : {v}" for k, v in r["informations_cles"].items()]
    else:
        o.append("- Aucune information repérée automatiquement.")
    o.append(f"- **Visite obligatoire** : {'OUI, attestation à joindre' if r['visite_obligatoire'] else 'non détectée (vérifier)'}")
    o += ["", "## Critères de jugement repérés", ""]
    if r["criteres"]:
        o += ["| Critère / sous-critère | Poids |", "|---|---|"]
        o += [f"| {c['critere']} | {c['poids']:g} {c['unite']} |" for c in r["criteres"]]
    else:
        o.append("Aucun critère pondéré repéré : vérifier le RC, sinon poser la question à l'acheteur.")
    o += ["", "## Pièces mentionnées", ""] + ([f"- [ ] {p}" for p in r["pieces_mentionnees"]] or ["- Aucune repérée."])
    o += ["", "## Points éliminatoires à contrôler avant envoi", ""]
    o += [f"- [ ] {e['texte']} _( {e['section']} )_" for e in r["points_eliminatoires"]] or ["- Aucun repéré automatiquement (vérifier le RC)."]
    c = r["compte"]
    o += ["", f"## Exigences ({c['OBLIGATOIRE']} obligatoires, {c['NOTÉE']} notées, {c['FACULTATIVE']} facultatives)", "",
          "| Type | Section | Exigence | Statut (FORT / PARTIEL / MANQUE) |", "|---|---|---|---|"]
    o += [f"| {e['type']} | {e['section']} | {e['texte'].replace('|', '/')} |  |" for e in r["exigences"]]
    return "\n".join(o) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description="Repère critères, pièces, obligations et dates dans un DCE (texte français).")
    ap.add_argument("--input", help="Fichier texte (.txt ou .md) du RC ou du DCE")
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    ap.add_argument("--exemple", action="store_true", help="Analyser un RC d'exemple")
    a = ap.parse_args()
    if a.exemple:
        texte = EXEMPLE
    elif a.input:
        texte = Path(a.input).read_text(encoding="utf-8", errors="replace")
    else:
        ap.error("donner --input FICHIER ou --exemple")
    r = analyser(texte)
    sys.stdout.write(json.dumps(r, ensure_ascii=False, indent=2) + "\n" if a.format == "json" else en_markdown(r))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
