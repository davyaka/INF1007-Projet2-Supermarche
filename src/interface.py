"""Interface locale : saisies, règles du jeu, graphique et historique."""
import json
import os
import tkinter as tk
from tkinter import ttk, messagebox

from src.jeu import Partie
from src.exceptions import DonneeInvalideError

from src.variables import VariableNumerique, VariableCategorielle
from src.modele import ModeleTicket
from src.donnees import RACINE

from datetime import datetime
from uuid import uuid4
from src.historique import Historique

from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class InterfaceJeu:
    def __init__(self, fenetre: tk.Tk) -> None:
        """Construit l'interface pour la fenêtre reçue ; propage une erreur de chargement du modèle."""
        self.modele = ModeleTicket()
        chemin_json = os.path.join(RACINE, "modeles", "metadonnees.json")
        self.modele.charger(os.path.join(RACINE, "modeles", "ticket.joblib"), chemin_json)
        with open(chemin_json, encoding="utf-8") as fichier:
            self.metadonnees = json.load(fichier)
        self.variables = {}
        self.fenetre = fenetre
        self.fenetre.title("Devine le prix en trois essais")
        self.fenetre.geometry("980x850")
        self.fenetre.minsize(900, 800)
        self.fenetre.configure(background="#edf4f7")
        self.configurer_style()

        entete = tk.Frame(fenetre, background="#16384b", padx=24, pady=14)
        entete.pack(fill="x")
        tk.Label(entete, text="LE JUSTE TICKET", background="#16384b", foreground="white",
                 font=("Segoe UI", 23, "bold")).pack(anchor="w")
        tk.Label(entete, text="Un achat. Un prix secret. Trois essais pour le retrouver.",
                 background="#16384b", foreground="#bbdfe5", font=("Segoe UI", 10)).pack(anchor="w")
        tk.Label(fenetre, text="Exercice pédagogique : ces estimations ne constituent pas une aide à la décision financière.",
                 background="#edf4f7", foreground="#4b6676", font=("Segoe UI", 9)).pack(side="bottom", pady=8)

        # Créer les trois onglets
        self.onglets = ttk.Notebook(fenetre)
        self.onglets.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        self.onglet_jeu = ttk.Frame(self.onglets)
        self.onglet_simulation = ttk.Frame(self.onglets)
        self.onglet_historique = ttk.Frame(self.onglets)

        self.onglets.add(
            self.onglet_jeu,
            text="Jeu"
        )
        self.onglets.add(
            self.onglet_simulation,
            text="Mes essais"
        )
        self.onglets.add(
            self.onglet_historique,
            text="Historique"
        )

        self.onglets.bind(
            "<<NotebookTabChanged>>",
            self.changement_onglet
        )


        # Titre de l'onglet Simulation
        ttk.Label(
            self.onglet_simulation,
            text="Tes propositions, étape par étape",
            font=("Arial", 20)
        ).pack(pady=20)

        # Créer un graphique Matplotlib
        self.figure_simulation = Figure(figsize=(8, 4), dpi=100, facecolor="white")
        self.graphique_simulation = self.figure_simulation.add_subplot(111)

        essais = [1, 2, 3]



        self.graphique_simulation.set_title("Évolution des propositions")
        self.graphique_simulation.set_xlabel("Numéro de l'essai")
        self.graphique_simulation.set_ylabel("Montant (unités monétaires)")
        self.graphique_simulation.set_xticks(essais)

        self.graphique_simulation.grid(True)

        # Intégrer le graphique dans Tkinter
        self.canvas_simulation = FigureCanvasTkAgg(
            self.figure_simulation,
            master=self.onglet_simulation
        )

        self.canvas_simulation.draw()

        self.canvas_simulation.get_tk_widget().pack(
            fill="both",
            expand=True,
            padx=20,
            pady=20
        )



        # Tableau de l'onglet Historique
        colonnes = (
            "date", "mode", "essais", "etat", "cible"
        )

        self.tableau_historique = ttk.Treeview(
            self.onglet_historique,
            columns=colonnes,
            show="headings"
        )

        titres = {
            "date": "Date",
            "mode": "Mode",
            "essais": "Essais",
            "etat": "Résultat",
            "cible": "Prix à trouver"
        }

        for colonne in colonnes:
            self.tableau_historique.heading(
                colonne,
                text=titres[colonne]
            )
            self.tableau_historique.column(
                colonne,
                width=140
            )

        self.tableau_historique.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        ttk.Button(
            self.onglet_historique,
            text="Actualiser l'historique",
            command=self.actualiser_historique
        ).pack(pady=10)

        self.partie = Partie()

        self.historique = Historique(os.path.join(RACINE, "historique_parties.csv"))
        self.id_manche = None
        self.enregistrement = None
        self.champs = {}

        cadre = ttk.LabelFrame(
            self.onglet_jeu,
            text="Caractéristiques de la transaction",
            padding=10
        )
        cadre.pack(pady=10)


        # Même contrat que le modèle : types, bornes et catégories viennent du JSON.
        for variable in self.metadonnees["variables"]:
            nom = variable["nom"]
            libelle = variable["libelle"]
            if variable["type"] == "categorielle":
                self.variables[nom] = VariableCategorielle(nom, libelle, variable["categories"])
            else:
                self.variables[nom] = VariableNumerique(
                    nom, libelle, variable["minimum"], variable["maximum"],
                    entier=variable["type"] == "entier"
                )
            ligne = ttk.Frame(cadre)
            ligne.pack(fill="x", pady=3)

            ttk.Label(
                ligne,
                text=libelle,
                width=22
            ).pack(side="left")

            if variable["type"] == "categorielle":
                champ = ttk.Combobox(
                    ligne,
                    values=variable["categories"],
                    state="readonly",
                    width=23
                )
            else:
                champ = ttk.Entry(ligne, width=25)

            champ.pack(side="left")
            self.champs[nom] = champ


        titre = ttk.Label(
            self.onglet_jeu,
            text="À toi de trouver le total !",
            style="Title.TLabel"
        )
        titre.pack(pady=8)

        self.bouton_commencer = ttk.Button(
            self.onglet_jeu,
            text="Commencer une partie",
            style="Accent.TButton",
            command=self.commencer
        )
        self.bouton_commencer.pack(pady=6)

        ttk.Label(
            self.onglet_jeu,
            text="Entre ta proposition :"
        ).pack(pady=10)

        self.champ_prix = ttk.Entry(self.onglet_jeu)
        self.champ_prix.pack(pady=10)

        self.bouton_proposer = ttk.Button(
            self.onglet_jeu,
            text="Valider mon prix",
            style="Accent.TButton",
            command=self.proposer,
            state="disabled"
        )
        self.bouton_proposer.pack(pady=6)

        self.message = ttk.Label(
            self.onglet_jeu,
            text="Clique sur Commencer une partie.",
            style="Result.TLabel",
            wraplength=780, justify="center"
        )
        self.message.pack(fill="x", padx=80, pady=10)

        self.bouton_historique = ttk.Button(
            self.onglet_jeu,
            text="Voir l'historique",
            command=self.afficher_historique
        )
        self.bouton_historique.pack(pady=6)



    def configurer_style(self) -> None:
        """Applique le thème et les couleurs ; ne renvoie rien et ne modifie pas les règles."""
        style = ttk.Style(self.fenetre)
        style.theme_use("clam")
        style.configure(".", font=("Segoe UI", 10), foreground="#16384b")
        style.configure("TFrame", background="white")
        style.configure("TLabel", background="white")
        style.configure("TLabelframe", background="white", bordercolor="#d6e4eb")
        style.configure("TLabelframe.Label", background="white", foreground="#087f8c", font=("Segoe UI", 11, "bold"))
        style.configure("TNotebook", background="#edf4f7", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(24, 9), background="#dbe8ed")
        style.map("TNotebook.Tab", background=[("selected", "white")], foreground=[("selected", "#087f8c")])
        style.configure("TButton", padding=(14, 7))
        style.configure("Accent.TButton", background="#087f8c", foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton", background=[("disabled", "#dbe5e9"), ("active", "#056775")], foreground=[("disabled", "#657985")])
        style.configure("TEntry", padding=4)
        style.configure("TCombobox", padding=3)
        style.configure("Title.TLabel", foreground="#087f8c", font=("Segoe UI", 18, "bold"))
        style.configure("Result.TLabel", background="#e7f4f1", padding=12, foreground="#16384b", font=("Segoe UI", 12))
        style.configure("Treeview", rowheight=30, fieldbackground="white")
        style.configure("Treeview.Heading", background="#16384b", foreground="white", padding=7)

    def commencer(self) -> None:
        #  Récupérer les sept valeurs saisies
        """Valide les sept champs et démarre une manche ; affiche les erreurs de saisie ou de fichier."""
        entrees = {}

        for nom, champ in self.champs.items():
            valeur = champ.get().strip()

            if not valeur:
                messagebox.showerror(
                    "Erreur",
                    f"Le champ '{nom}' ne peut pas être vide."
                )
                return

            entrees[nom] = valeur

        # Valider les saisies puis calculer une seule prédiction pour la manche.
        try:
            for nom, variable in self.variables.items():
                entrees[nom] = variable.valider(entrees[nom])
            prediction = self.modele.predire(entrees)
            self.partie.demarrer(prediction)
        except (DonneeInvalideError, ValueError) as erreur:
            messagebox.showerror("Erreur", str(erreur))
            return

        self.mettre_a_jour_simulation([])

        # Créer l'enregistrement de la nouvelle manche
        self.id_manche = str(uuid4())

        self.enregistrement = {
            "id_manche": self.id_manche,
            "horodatage": datetime.now().isoformat(
                timespec="seconds"
            ),
            "mode": "Jeu",
            "entrees": entrees.copy(),
            "prediction_brute": prediction,
            "cible": self.partie.informations()["cible"],
            "tolerance": self.partie.informations()["tolerance"],
            "propositions": [],
            "indices": [],
            "essais_utilises": 0,
            "etat": "EN_COURS"
        }

        try:
            self.historique.ajouter(self.enregistrement)
        except (OSError, ValueError) as erreur:
            messagebox.showerror("Erreur d'historique", str(erreur))

        # Les caractéristiques restent fixes pendant les trois propositions.
        for champ in self.champs.values():
            champ.config(state="disabled")
        self.bouton_commencer.config(state="disabled")
        self.champ_prix.delete(0, tk.END)
        self.bouton_proposer.config(state="normal")

        self.message.config(
            text="Partie commencée ! Tu as 3 essais."
        )



    def changement_onglet(self, evenement: tk.Event) -> None:
        """Actualise les données quand on ouvre l'onglet Historique."""
        if self.onglets.select() == str(self.onglet_historique):
            self.actualiser_historique()



    def proposer(self) -> None:
        """Évalue la proposition et actualise la manche ; affiche les erreurs sans perdre une chance invalide."""
        montant = self.champ_prix.get()

        try:
            # 1. Vérifier la proposition avec le jeu
            resultat = self.partie.proposer(montant)

        except DonneeInvalideError as erreur:
            messagebox.showerror("Erreur", str(erreur))
            return

        # 2. Enregistrer uniquement une proposition valide
        self.enregistrement["propositions"].append(montant)

        self.enregistrement["indices"].append(
            resultat["indice"]
        )

        self.enregistrement["essais_utilises"] += 1
        self.enregistrement["etat"] = resultat["etat"]

        # 3. Mettre à jour le fichier CSV
        try:
            self.historique.ajouter(self.enregistrement)
        except (OSError, ValueError) as erreur:
            messagebox.showerror(
                "Erreur d'historique",
                f"Impossible de sauvegarder la partie : {erreur}"
            )

        # Actualiser le graphique après chaque proposition valide
        self.mettre_a_jour_simulation(
            self.enregistrement["propositions"],
            cible=(
                resultat["cible"]
                if resultat["etat"] != "EN_COURS"
                else None
            )
        )

        # 4. Afficher le résultat dans la fenêtre
        texte = (
            f"{resultat['indice']}\n"
            f"Essais restants : {resultat['essais_restants']}"
        )

        if resultat["etat"] != "EN_COURS":
            texte += (
                f"\nTotal à trouver : {resultat['cible']:.2f}"
            )
            self.bouton_proposer.config(state="disabled")
            self.bouton_commencer.config(state="normal", text="Nouvelle partie")
            for nom, champ in self.champs.items():
                etat = "readonly" if isinstance(self.variables[nom], VariableCategorielle) else "normal"
                champ.config(state=etat)

        self.message.config(text=texte)
        self.champ_prix.delete(0, tk.END)



    def afficher_historique(self) -> None:
        """Affiche l'onglet Historique et actualise les données."""
        self.actualiser_historique()
        self.onglets.select(self.onglet_historique)


    def actualiser_historique(self) -> None:
        """Actualise le tableau des parties enregistrées."""

        # Effacer les anciennes lignes
        for ligne in self.tableau_historique.get_children():
            self.tableau_historique.delete(ligne)

        try:
            parties = self.historique.lire()

        except (OSError, ValueError) as erreur:
            messagebox.showerror(
                "Erreur",
                f"Impossible de lire l'historique : {erreur}"
            )
            return

        for partie in parties:
            # Ne pas révéler le prix d'une partie en cours
            cible = (
                "Secret"
                if partie["etat"] == "EN_COURS"
                else partie["cible"]
            )

            self.tableau_historique.insert(
                "",
                "end",
                values=(
                    partie["horodatage"],
                    partie["mode"],
                    partie["essais_utilises"],
                    partie["etat"],
                    cible
                )
            )

    def mettre_a_jour_simulation(self, propositions: list[str | float], cible: float | None=None) -> None:
        """Actualise le graphique à partir des propositions."""

        graphique = self.graphique_simulation
        graphique.clear()

        essais = list(range(1, len(propositions) + 1))

        if propositions:
            graphique.plot(
                essais,
                [float(prix) for prix in propositions],
                marker="o",
                color="#087f8c", linewidth=2.5, markersize=8, label="Tes propositions"
            )

        # La cible n'est affichée que si elle est autorisée
        if cible is not None:
            graphique.axhline(
                y=float(cible),
                linestyle="--",
                color="#d67a22", linewidth=2, label="Total prédit"
            )

        graphique.set_title("Évolution des propositions")
        graphique.set_xlabel("Numéro de l'essai")
        graphique.set_ylabel("Montant (unités monétaires)")
        graphique.set_xticks([1, 2, 3])
        graphique.set_facecolor("#f4f9fb")
        graphique.grid(axis="y", color="#d6e4eb")

        if propositions or cible is not None:
            graphique.legend()

        self.figure_simulation.tight_layout()
        self.canvas_simulation.draw()


if __name__ == "__main__":
    fenetre = tk.Tk()
    application = InterfaceJeu(fenetre)
    fenetre.mainloop()

