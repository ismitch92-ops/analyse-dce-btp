---
name: analyse-dce-btp
description: "À utiliser dès qu'un DCE (dossier de consultation des entreprises) de marché public ou privé de BTP arrive : RC, CCTP, CCAP, DPGF/BPU/DQE. Extrait les critères de jugement et leur pondération, les pièces exigées, les obligations et les motifs d'irrecevabilité, confronte le DCE aux preuves de l'entreprise et aide à décider de répondre ou non avant de rédiger le mémoire technique."
license: MIT
metadata:
  version: 1.0.0
  langue: fr
  inspiration: "rfp-responder (alirezarezvani/claude-skills, MIT), adapté aux marchés de travaux français"
---

# Analyse de DCE BTP

## Objectif

Avant d'écrire une seule ligne du mémoire technique, répondre à cinq questions :

1. **Que demande vraiment l'acheteur ?** Critères et sous-critères de jugement avec leur pondération, pièces à fournir, obligations (visite, échantillons, variantes, délais), date et mode de remise.
2. **Qu'est-ce qui peut nous éliminer ?** Pièces manquantes, visite obligatoire non faite, signature, format de remise, offre hors délai : tout ce qui rend une offre irrégulière, inacceptable ou inappropriée.
3. **Où sommes-nous forts, moyens ou absents ?** Pour chaque exigence : FORT / PARTIEL / MANQUE, chaque FORT étant prouvé (référence de chantier, qualification Qualibat, certification, attestation, CV, matériel en propre).
4. **Où mettre l'effort de rédaction ?** Le mémoire suit l'ordre et le poids des sous-critères de la valeur technique, pas l'ordre qui nous arrange.
5. **Répond-on ?** Verdict RÉPONDRE / RÉPONDRE EN GROUPEMENT OU SOUS-TRAITANCE / NE PAS RÉPONDRE, avec les facteurs qui l'expliquent.

**Règle absolue : le skill n'invente jamais une référence, un effectif, une qualification ou un engagement.** Un manque est signalé, pas maquillé. La direction décide de le combler, de s'associer ou de renoncer.

## Quand l'utiliser

- Un DCE vient d'arriver (plateforme de dématérialisation, mail, lien).
- Il faut préparer la réunion « on y va ou pas ».
- On commence le plan du mémoire technique et il faut le caler sur les critères.
- Relecture finale : vérifier que tout ce que le RC exige est bien dans le dossier.

**Ne pas utiliser pour :** le chiffrage détaillé (métrés, sous-détails de prix), la négociation après attribution, ou l'analyse juridique d'un litige.

## Démarche

### Étape 0 — Questions de cadrage (une à la fois)

Poser ces questions une par une, avec une réponse recommandée, avant de lancer les scripts. Ne pas les regrouper.

1. **« Quels sont les critères de jugement et leur pondération ? »** Si le RC ne les détaille pas, le noter : c'est une question à poser à l'acheteur via la plateforme avant la date limite des questions.
2. **« Y a-t-il une visite obligatoire, et est-elle faite ou planifiée ? »** Une visite obligatoire manquée rend l'offre irrégulière.
3. **« Le lot correspond-il à notre cœur de métier et à nos qualifications ? »** Comparer aux qualifications et capacités exigées.
4. **« Avons-nous au moins 2 ou 3 références comparables récentes (nature, montant, type de maître d'ouvrage) ? »** Sans référence comparable, la valeur technique sera faible.
5. **« Avons-nous la charge disponible sur la période d'exécution (équipes, encadrement, matériel) ? »**
6. **« Connaît-on l'acheteur, le maître d'œuvre, les concurrents probables ? »**
7. **« Quel seuil de décision s'est-on fixé avant de lire ce DCE ? »** Si aucun seuil n'existe, en fixer un maintenant.

### Étape 1 — Lire le DCE

Extraire le texte des pièces (RC en priorité, puis CCAP, CCTP, cadre de réponse s'il existe) dans un fichier texte, puis :

```bash
python scripts/analyse_dce.py --input rc.txt --format markdown > analyse.md
python scripts/analyse_dce.py --input rc.txt --format json > analyse.json
```

Le script repère :
- les **critères et sous-critères** avec leur pondération (% ou points) ;
- les **exigences** classées OBLIGATOIRE (doit, devra, obligatoire, à peine d'irrecevabilité…), NOTÉE (critère, apprécié, noté, pondération…) ou FACULTATIVE (peut, pourra, facultatif, variante autorisée…) ;
- les **pièces demandées** (DUME, DC1, DC2, mémoire technique, DPGF, BPU, DQE, attestations, assurances, Kbis…) ;
- les **informations clés** : date limite de remise, visite, délai de validité des offres, durée ou délai d'exécution, variantes, PSE, allotissement.

C'est un repérage par mots-clés : **toujours relire le RC soi-même** et compléter ce que le script a manqué (tableaux, annexes scannées, formulations inhabituelles).

### Étape 2 — Confronter aux preuves de l'entreprise

Remplir `assets/fiche_preuves_entreprise.md` (références, qualifications, effectifs, matériel, certifications, démarches QSE). Pour chaque exigence et chaque sous-critère noté, attribuer :

- **FORT** : une preuve vérifiable existe et peut être jointe ;
- **PARTIEL** : on sait faire mais la preuve est faible ou incomplète ;
- **MANQUE** : ni compétence ni preuve.

Produire un tableau de conformité : exigence → statut → preuve → où elle apparaîtra dans le mémoire (chapitre, page).

### Étape 3 — Décider

Remplir `assets/fiche_go_no_go.json` puis :

```bash
python scripts/go_no_go.py --input fiche_go_no_go.json --format markdown
```

Le score est **indicatif**. Il sert à forcer une discussion honnête, pas à décider à la place de la direction. Une offre avec un MANQUE sur une exigence éliminatoire est en NE PAS RÉPONDRE tant que le manque n'est pas comblé.

### Étape 4 — Préparer le plan du mémoire

Si la décision est de répondre :
- un chapitre par sous-critère de la valeur technique, **dans l'ordre du RC et avec ses intitulés exacts** ;
- un volume de rédaction proportionnel à la pondération ;
- s'il existe un cadre de mémoire imposé, le respecter à la lettre (questions, nombre de pages, format) ;
- pour chaque chapitre : les preuves FORT à mettre en avant, les PARTIEL à renforcer, les MANQUE à traiter (sous-traitance, embauche, location, ou silence assumé).

## Livrables

1. Fiche de synthèse du DCE (une page) : objet, lot, acheteur, maître d'œuvre, date limite, visite, critères pondérés, pièces.
2. Liste des points éliminatoires à contrôler avant envoi.
3. Tableau de conformité FORT / PARTIEL / MANQUE.
4. Verdict de réponse argumenté.
5. Plan du mémoire technique calé sur les sous-critères.

## Repères

- `references/marches_publics_reperes.md` : vocabulaire du DCE, offres irrégulières / inacceptables / inappropriées, pièces courantes, critères habituels.
- `references/erreurs_frequentes.md` : ce qui fait perdre des points ou éliminer une offre.

## Principes

- **Le RC fait foi.** On répond à ce qui est demandé, dans l'ordre demandé, avec les mots de l'acheteur.
- **Chaque affirmation se prouve.** « Nous sommes spécialistes de… » ne vaut rien sans référence, photo, attestation ou CV.
- **Le mémoire parle du chantier de l'acheteur, pas de l'entreprise en général.** Un mémoire qui pourrait être envoyé tel quel pour un autre chantier sera mal noté.
- **Les vérifications de cadre juridique (articles du Code de la commande publique, CCAG applicable) se font sur les textes en vigueur**, pas de mémoire.
