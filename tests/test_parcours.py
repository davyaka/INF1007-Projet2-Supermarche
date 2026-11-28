"""Cas limites du jeu et raccordement du contrôleur au vrai modèle, sans fenêtre."""

from unittest.mock import Mock, patch

import pytest

from src.donnees import RACINE
from src.exceptions import DonneeInvalideError
from src.historique import Historique
from src.interface import InterfaceJeu
from src.jeu import Partie
from src.modele import ModeleTicket
from src.variables import VariableCategorielle, VariableNumerique
import json
import os


@pytest.mark.parametrize("montant", ["95", "105"])
def test_bornes_tolerance_incluses(montant):
    partie = Partie()
    partie.demarrer(100)
    assert partie.proposer(montant)["etat"] == "GAGNE"


@pytest.mark.parametrize("montant,indice", [("94.99", "plus élevé"), ("105.01", "plus bas")])
def test_hors_tolerance_et_cible_cachee(montant, indice):
    partie = Partie()
    partie.demarrer(100)
    resultat = partie.proposer(montant)
    assert indice in resultat["indice"]
    assert "cible" not in resultat
    assert resultat["essais_restants"] == 2


@pytest.mark.parametrize("montant", ["", "NaN", "Infinity", "-1", "1e999"])
def test_erreurs_ne_consomment_pas_essai(montant):
    partie = Partie()
    partie.demarrer(100)
    with pytest.raises(DonneeInvalideError):
        partie.proposer(montant)
    assert partie.essais_restants() == 3


def test_gagner_au_troisieme_et_recommencer():
    partie = Partie()
    partie.demarrer(100)
    partie.proposer("20")
    partie.proposer("40")
    assert partie.proposer("100")["etat"] == "GAGNE"
    with pytest.raises(DonneeInvalideError):
        partie.proposer("100")
    partie.demarrer(200)
    assert partie.essais_restants() == 3
    assert partie.informations()["cible"] == 200


def test_raccordement_interface_modele_et_historique(tmp_path):
    """Deux situations prédisent deux cibles ; invalide/secret/sauvegarde restent cohérents."""
    # Les widgets sont remplacés par des doubles : aucune fenêtre ni écran en CI.
    app = object.__new__(InterfaceJeu)
    app.modele = ModeleTicket()
    app.modele.charger(os.path.join(RACINE, "modeles", "ticket.joblib"),
                       os.path.join(RACINE, "modeles", "metadonnees.json"))
    with open(os.path.join(RACINE, "modeles", "metadonnees.json"), encoding="utf-8") as fichier:
        metadata = json.load(fichier)
    app.variables = {}
    for v in metadata["variables"]:
        app.variables[v["nom"]] = (VariableCategorielle(v["nom"], v["libelle"], v["categories"])
            if v["type"] == "categorielle" else VariableNumerique(v["nom"], v["libelle"],
                v["minimum"], v["maximum"], entier=v["type"] == "entier"))
    saisies = dict(prix_unitaire="50", categorie="Food and beverages", type_client="Member",
                   succursale="A", paiement="Cash", heure="13", jour_semaine="samedi")
    app.champs = {nom: Mock() for nom in saisies}
    for nom, valeur in saisies.items():
        app.champs[nom].get.return_value = valeur
    app.partie = Partie()
    app.historique = Historique(str(tmp_path / "historique.csv"))
    for nom in ["champ_prix", "bouton_commencer", "bouton_proposer", "message", "tableau_historique"]:
        setattr(app, nom, Mock())
    app.tableau_historique.get_children.return_value = []
    app.mettre_a_jour_simulation = Mock()
    app.commencer()
    prix1 = app.enregistrement["prediction_brute"]
    assert prix1 == pytest.approx(292.0296988810851)
    app.actualiser_historique()
    assert app.tableau_historique.insert.call_args.kwargs["values"][-1] == "Secret"
    app.champ_prix.get.return_value = "texte"
    with patch("src.interface.messagebox.showerror") as erreur:
        app.proposer()
        erreur.assert_called_once()
    assert app.partie.essais_restants() == 3
    app.champ_prix.get.return_value = str(prix1)
    app.proposer()
    assert app.enregistrement["etat"] == "GAGNE"
    app.champs["prix_unitaire"].get.return_value = "80"
    app.commencer()
    assert app.enregistrement["prediction_brute"] != pytest.approx(prix1)
    assert len(app.historique.lire()) == 2
