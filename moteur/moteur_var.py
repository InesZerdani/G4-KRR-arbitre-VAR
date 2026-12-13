# KRR — Projet G4 : arbitre VAR symbolique (rendu 4, prototype de règles)
# Philémon VITTET, Ines ZERDANI, Sidi HAMADI, Patrick YVAN EYIKE
#
# Pour lancer : python moteur_var.py
#
# Moteur de chaînage avant repris du fichier de la séance 3
# (KRR_S3_moteur_chainage_avant.py), avec trois ajouts :
#   1. les faits et les règles du projet (lois 11 et 12 de l'IFAB, protocole VAR) ;
#   2. un pré-traitement Python qui calcule les comparaisons de positions
#      (le moteur ne fait pas de calculs, remarque 3 de l'enseignante) ;
#   3. un module d'explication : chaque fait déduit est affiché avec la règle
#      utilisée et les faits qui l'ont déclenchée.
#
# Notation : un fait = un tuple (prédicat, arguments...).
# Dans les règles, un argument qui commence par une majuscule est une variable.
# Aucune règle n'utilise la négation : c'est du Datalog pur.

# ---------------------------------------------------------------------------
# 1. Base de règles
# ---------------------------------------------------------------------------
# (nom, conclusion, conditions)
regles = [
    # Loi 11 — hors-jeu
    ("R1", ("PositionHorsJeu", "X"),
           [("DansCampAdverse", "X"), ("PlusPresDuBut", "X", "ballon"),
            ("AvantDernierDefenseur", "Y"), ("PlusPresDuBut", "X", "Y")]),
    ("R2", ("FauteHorsJeu", "X"),
           [("PositionHorsJeu", "X"), ("PrendPartAuJeu", "X"),
            ("RecoitBallon", "X", "A"), ("TypeAction", "A", "T"), ("JeuCourant", "T")]),
    # Loi 12 — fautes et cartons
    ("R3", ("Jaune", "F"),             [("Temeraire", "F")]),
    ("R4", ("RougeDirect", "F"),       [("ExcesDeForce", "F")]),
    ("R5", ("OccasionManifeste", "F"),
           [("PresDuBut", "F"), ("VersLeBut", "F"),
            ("ControlePossible", "F"), ("DefenseursDistances", "F")]),
    ("R6", ("RougeDirect", "F"),       [("OccasionManifeste", "F"), ("HorsSurface", "F")]),
    ("R7", ("Jaune", "F"),
           [("OccasionManifeste", "F"), ("DansSurface", "F"), ("JoueLeBallon", "F")]),
    ("R8", ("RougeDirect", "F"),
           [("OccasionManifeste", "F"), ("DansSurface", "F"), ("NeJouePasLeBallon", "F")]),
    ("R9", ("ExcluDeuxJaunes", "J"),
           [("Jaune", "F"), ("Auteur", "F", "J"), ("DejaAverti", "J")]),
    # Protocole VAR : la disjonction de la règle 10 donne quatre règles Datalog
    ("R10a", ("Revisable", "F", "but"),      [("But", "F")]),
    ("R10b", ("Revisable", "F", "penalty"),  [("Penalty", "F")]),
    ("R10c", ("Revisable", "F", "rouge"),    [("RougeDirect", "F")]),
    ("R10d", ("Revisable", "F", "identite"), [("ErreurIdentite", "F")]),
    ("R10",  ("VarPeutIntervenir", "F", "T"),
           [("Revisable", "F", "T"), ("ErreurClaire", "F", "T")]),
    # Règles auxiliaires : définition de l'exclusion
    ("A1", ("Exclu", "J"), [("ExcluDeuxJaunes", "J")]),
    ("A2", ("Exclu", "J"), [("RougeDirect", "F"), ("Auteur", "F", "J")]),
]

# ---------------------------------------------------------------------------
# 2. Moteur de chaînage avant (code de la séance 3, faits passés en paramètre)
# ---------------------------------------------------------------------------
def unifier(motif, fait, valeurs):
    if motif[0] != fait[0] or len(motif) != len(fait):
        return None
    valeurs = dict(valeurs)
    for m, f in zip(motif[1:], fait[1:]):
        if m[0].isupper():                    # m est une variable
            if valeurs.setdefault(m, f) != f:
                return None
        elif m != f:                          # m est une constante
            return None
    return valeurs


def satisfaire(conds, valeurs, faits):
    if not conds:
        yield valeurs
        return
    for fait in list(faits):
        v2 = unifier(conds[0], fait, valeurs)
        if v2 is not None:
            yield from satisfaire(conds[1:], v2, faits)


def instancier(motif, valeurs):
    return tuple(valeurs.get(t, t) for t in motif)


def chainage_avant(faits):
    """Applique les règles jusqu'au point fixe. Renvoie les faits déduits,
    dans l'ordre, avec leur justification (règle, faits déclencheurs)."""
    faits = set(faits)
    justif = {}
    nouveau = True
    while nouveau:
        nouveau = False
        for nom, concl, conds in regles:
            for valeurs in list(satisfaire(conds, {}, faits)):
                f = instancier(concl, valeurs)
                if f not in faits:
                    faits.add(f)
                    nouveau = True
                    declencheurs = [instancier(c, valeurs) for c in conds]
                    justif[f] = (nom, declencheurs)
                    # Module d'explication (jalon de la séance 4)
                    print(f"Déduit : {f} — par {nom}, à partir de {declencheurs}")
    return faits, justif


def pourquoi(fait, justif, indent=""):
    """Chaîne complète de justification d'un fait (arbre de preuve)."""
    if fait not in justif:
        print(indent + str(fait) + "  [fait d'entrée]")
        return
    nom, declencheurs = justif[fait]
    print(indent + str(fait) + "  [" + nom + "]")
    for d in declencheurs:
        pourquoi(d, justif, indent + "    ")


# ---------------------------------------------------------------------------
# 3. Pré-traitement : les positions deviennent des faits (remarque 3)
# ---------------------------------------------------------------------------
# Abscisse x en mètres, de 0 à 105 ; l'équipe attaquante joue vers x = 105.
LIGNE_MEDIANE = 52.5


def faits_de_position(attaquants, defenseurs, x_ballon):
    """attaquants, defenseurs : dict nom -> abscisse x (gardien compris).
    Renvoie les faits DansCampAdverse, AvantDernierDefenseur, PlusPresDuBut."""
    faits = set()
    tries = sorted(defenseurs, key=lambda d: defenseurs[d], reverse=True)
    avant_dernier = tries[1]          # le dernier est en général le gardien
    faits.add(("AvantDernierDefenseur", avant_dernier))
    for a, x in attaquants.items():
        if x > LIGNE_MEDIANE:
            faits.add(("DansCampAdverse", a))
        if x > x_ballon:
            faits.add(("PlusPresDuBut", a, "ballon"))
        for d, xd in defenseurs.items():
            if x > xd:
                faits.add(("PlusPresDuBut", a, d))
    return faits


# ---------------------------------------------------------------------------
# 4. Scénarios
# ---------------------------------------------------------------------------
def scenario(titre, faits, a_expliquer=()):
    print("\n" + "=" * 78)
    print(titre)
    print("=" * 78)
    tous, justif = chainage_avant(faits)
    for f in a_expliquer:
        print("\nPourquoi", f, "?")
        if f in tous:
            pourquoi(f, justif, "  ")
        else:
            print("  non déduit")
    return tous


# S1 — l'exemple de la fiche : d4 tacle a9 dans la surface en jouant le ballon.
# a9 partait seul au but. Penalty. d4 a déjà un carton jaune.
S1 = {
    ("Auteur", "f1", "d4"), ("Victime", "f1", "a9"),
    ("PresDuBut", "f1"), ("VersLeBut", "f1"),
    ("ControlePossible", "f1"), ("DefenseursDistances", "f1"),
    ("DansSurface", "f1"), ("JoueLeBallon", "f1"),
    ("Penalty", "f1"), ("DejaAverti", "d4"),
    # On conteste l'exclusion : le VAR peut-il revoir le second jaune ?
    ("ErreurClaire", "f1", "exclusion"),
}

# S2 — hors-jeu : passe en profondeur de a8 vers a7.
positions = faits_de_position(
    attaquants={"a7": 90.0, "a10": 70.0},
    defenseurs={"g1": 103.0, "d2": 88.0, "d3": 85.0},
    x_ballon=80.0,
)
S2 = positions | {
    ("PrendPartAuJeu", "a7"), ("RecoitBallon", "a7", "p1"),
    ("TypeAction", "p1", "passe"),
    ("JeuCourant", "passe"), ("JeuCourant", "centre"), ("JeuCourant", "tir"),
}

# S3 — même action, mais le ballon vient d'une touche (question 5 de la fiche).
S3 = (S2 - {("TypeAction", "p1", "passe")}) | {("TypeAction", "p1", "touche")}

# S4 — rouge direct (excès de force) et erreur claire de l'arbitre : le VAR intervient.
S4 = {
    ("Auteur", "f2", "d5"), ("Victime", "f2", "a11"),
    ("ExcesDeForce", "f2"), ("ErreurClaire", "f2", "rouge"),
}

# S5 — même action que S1, mais l'erreur claire porte sur le penalty
# (remarque de l'enseignante) : le penalty est révisable, le VAR intervient.
S5 = (S1 - {("ErreurClaire", "f1", "exclusion")}) | {("ErreurClaire", "f1", "penalty")}

if __name__ == "__main__":
    scenario("S1 — d4 tacle a9 dans la surface (exemple de la fiche)", S1,
             [("Exclu", "d4"), ("VarPeutIntervenir", "f1", "exclusion")])
    scenario("S2 — hors-jeu sur une passe", S2, [("FauteHorsJeu", "a7")])
    scenario("S3 — la même action, ballon reçu d'une touche", S3,
             [("FauteHorsJeu", "a7")])
    scenario("S4 — excès de force, erreur claire : VAR", S4,
             [("VarPeutIntervenir", "f2", "rouge")])
    scenario("S5 — d4 tacle a9, erreur claire sur le penalty : VAR", S5,
             [("VarPeutIntervenir", "f1", "penalty")])
