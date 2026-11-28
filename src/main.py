
import tkinter as tk
from tkinter import messagebox
from .interface import InterfaceJeu


def main() -> None:
    """Lance le jeu Devine le prix en trois essais."""
    fenetre = tk.Tk()
    try:
        application = InterfaceJeu(fenetre)
    except (OSError, ValueError) as erreur:
        messagebox.showerror("Démarrage impossible", f"Impossible de charger le modèle : {erreur}")
        fenetre.destroy()
        return
    fenetre.mainloop()


if __name__ == "__main__":
    main()

