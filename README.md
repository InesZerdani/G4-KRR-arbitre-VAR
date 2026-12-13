# Arbitre VAR symbolique — Projet KRR, groupe G4

ECE Paris, MSc2 IA — cours *Knowledge Representation and Reasoning* (Rim Mazhoud Khouaja).
Philémon VITTET, Ines ZERDANI, Sidi HAMADI, Patrick YVAN EYIKE.

Le système décide du hors-jeu et des cartons à partir des lois du jeu de l'IFAB (loi 11, loi 12, protocole VAR), et explique chaque décision.

## Contenu

| Dossier | Fichier | Rôle |
|---|---|---|
| `ontologie/` | `G4_arbitre_VAR.owl` | ontologie OWL (Protégé), raisonneur HermiT |
| `ontologie/` | `G4_arbitre_VAR.ttl` | la même ontologie en Turtle |
| `moteur/` | `moteur_var.py` | règles Datalog et moteur de chaînage avant avec explication |
| `notebook/` | `G4_KRR_requetes_SPARQL.ipynb` | 3 requêtes SPARQL, sans et avec inférence (Colab) |
| `ontologie/` | `G4_shapes.ttl` | forme SHACL de validation des fautes |
| `docs/` | rapport et diapositives | PDF |

## Lancer

```bash
# Moteur de règles (Python 3, aucune dépendance)
python moteur/moteur_var.py
```

Notebook : ouvrir `notebook/G4_KRR_requetes_SPARQL.ipynb` dans Google Colab et tout exécuter. Le `.ttl` est téléchargé automatiquement depuis ce dépôt.

Ontologie : ouvrir `ontologie/G4_arbitre_VAR.owl` dans Protégé 5.6, puis *Reasoner > HermiT > Start reasoner*.

## Ce que montre l'inférence

| Question | Sans inférence | RDFS | OWL RL |
|---|---|---|---|
| Tous les joueurs | — | a9, d4, d5 | a9, d4, d5 |
| Fautes DOGSO | — | — | f1, f2 |
| Fautes révisables par le VAR | — | — | f2 |
| Joueurs exclus | — | — | d4 (HermiT : d4, d5) |
