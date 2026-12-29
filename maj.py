"""Régénère torn-crime-morale-fork.user.js à partir de la dernière version de Crime Morale.

Usage : python maj.py
Télécharge l'original sur Greasy Fork, applique les corrections ci-dessous et écrit le fork.
Si une ligne à corriger a changé dans l'original, s'arrête sans rien écrire.
"""
import re
import sys
from pathlib import Path

ICI = Path(__file__).parent
sys.path.insert(0, str(ICI.parents[1] / "SecondBrain/3-RESOURCES/Torn/outils"))
from torn_commun import greasyfork

FORK = ICI / "torn-crime-morale-fork.user.js"
RAW = "https://raw.githubusercontent.com/LittleBigDev/torn-crime-morale-fork/main/torn-crime-morale-fork.user.js"

# Script relancé plusieurs fois dans la même page : la garde de l'original est posée sur window, que le bac à sable du
# gestionnaire peut renouveler à chaque lancement. Marque posée aussi sur la page, commune à tous les lancements ;
# sans elle, un libellé « Morale » et une interception de fetch de plus à chaque fois
CORRECTIONS = [
    ("  window.CRIME_MORALE_INJECTED = true;\n",
     "  window.CRIME_MORALE_INJECTED = true;\n"
     "  // Fork: window can differ on each run (userscript sandbox), so the page itself is marked too\n"
     "  if (document.documentElement?.hasAttribute('data-crime-morale')) {\n"
     "    return;\n"
     "  }\n"
     "  document.documentElement?.setAttribute('data-crime-morale', '');\n", 1),
    ("      clearInterval(interval);\n      $container.append(`<span>Morale",
     "      clearInterval(interval);\n"
     "      if (document.getElementById('crime-morale-value')) {\n"
     "        return;\n"
     "      }\n"
     "      $container.append(`<span>Morale", 1),
]
# Révision du fork, à augmenter à chaque changement des corrections (sinon Violentmonkey ne met pas à jour)
REVISION = 1


def entete(code, version):
    code = re.sub(r"^// @(downloadURL|updateURL).*\n", "", code, flags=re.M)
    for cle, val in (("name", "Crime Morale (fork Workaround)"),
                     ("namespace", "workaround.crime-morale-fork"),
                     ("version", f"{version}-fork.{REVISION}"),
                     ("description", f"Fork of Crime Morale {version}: runs only once per page (no more repeated Morale labels).")):
        code, n = re.subn(rf"^// @{cle}( +).*$", lambda m: f"// @{cle}{m[1]}{val}", code, count=1, flags=re.M)
        if n != 1:
            raise SystemExit(f"En-tête : @{cle} introuvable")
    # Mise à jour automatique par Violentmonkey depuis le dépôt GitHub
    return re.sub(r"^(// @version .*\n)", rf"\1// @downloadURL {RAW}\n// @updateURL   {RAW}\n", code, count=1, flags=re.M)


if __name__ == "__main__":
    version, code = greasyfork(606034)
    code = code.replace("\r\n", "\n")
    erreurs = []
    for motif, remplacement, attendu in CORRECTIONS:
        trouve = code.count(motif)
        if trouve != attendu:
            erreurs.append(f"{trouve} occurrence(s) au lieu de {attendu} : {motif.splitlines()[0]}")
        code = code.replace(motif, remplacement)
    if erreurs:
        raise SystemExit("Original modifié, fork non écrit. À adapter dans maj.py :\n  " + "\n  ".join(erreurs))
    FORK.write_text(entete(code, version), encoding="utf-8", newline="\n")
    print(f"Fork écrit : Crime Morale {version}-fork. Commit et push : Violentmonkey le met à jour depuis GitHub.")
