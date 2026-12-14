# Skills BTP

Skills pour Claude (et autres agents compatibles) destinés aux réponses aux appels d'offres de travaux.

## analyse-dce-btp

Analyse un DCE (RC, CCTP, CCAP, cadre de prix) : critères de jugement et pondération, pièces exigées, points éliminatoires, confrontation aux preuves de l'entreprise et aide à la décision de répondre, avant la rédaction du mémoire technique.

### Installation

```bash
npx skills add ismitch92-ops/analyse-dce-btp --skill analyse-dce-btp
```

### Contenu

- `skills/analyse-dce-btp/SKILL.md` : la démarche
- `skills/analyse-dce-btp/scripts/analyse_dce.py` : repérage des critères, pièces, obligations et dates
- `skills/analyse-dce-btp/scripts/go_no_go.py` : aide à la décision de réponse
- `skills/analyse-dce-btp/assets/` : fiches à remplir
- `skills/analyse-dce-btp/references/` : repères marchés publics et erreurs fréquentes

Inspiré de la démarche du skill rfp-responder (alirezarezvani/claude-skills, licence MIT), réécrit et adapté aux marchés de travaux français.
