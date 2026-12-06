"""
Met à jour les extraits de données DANS le classeur Tableau packagé (.twbx) à partir du
classeur Excel, sans ouvrir Tableau. Il ne reste plus qu'à republier sur Tableau Public.

Usage :
  python actualiser_twbx.py "<classeur.twbx>" "<Pipeline_commercial.xlsx>"

- Fermez le classeur dans Tableau avant de lancer le script.
- Une copie de l'ancien .twbx est gardée dans le dossier Sauvegardes du projet.
- Nécessite : pip install tableauhyperapi pandas openpyxl
Code de sortie : 0 = OK, 1 = erreur.
"""
import datetime as dt
import math
import os
import shutil
import sys
import tempfile
import zipfile

import pandas as pd
from tableauhyperapi import HyperProcess, Telemetry, Connection, Inserter

# préfixe du nom de table dans l'extrait  ->  feuille Excel
TABLES = [("Sales Pipeline Executive Final", "Sales Pipeline Executive Final"),
          ("Sales Pipeline Executive ", "Sales Pipeline Funnel"),      # source « entonnoir »
          ("Activities", "Activities"),
          ("Appraisal", "Appraisal")]


def conv(v, typ):
    if v is None or v is pd.NaT or (isinstance(v, float) and math.isnan(v)):
        return None
    s = str(typ)
    if s.startswith(("BIG_INT", "INT", "SMALL_INT")): return int(v)
    if s.startswith("DOUBLE"): return float(v)
    if s.startswith("BOOL"): return bool(v)
    if s.startswith("DATE"): return pd.Timestamp(v).date()
    return str(v)


def main(twbx, excel):
    feuilles = pd.read_excel(excel, sheet_name=None)
    tmpdir = tempfile.mkdtemp()
    with zipfile.ZipFile(twbx) as z:
        z.extractall(tmpdir); membres = z.namelist()
    extraits = [m for m in membres if m.lower().endswith((".hyper", ".tmp")) and m.startswith("Data/")]
    maj = 0
    with HyperProcess(Telemetry.DO_NOT_SEND_USAGE_DATA_TO_TABLEAU) as hp:
        for m in extraits:
            chemin = os.path.join(tmpdir, m)
            try:
                conn = Connection(hp.endpoint, chemin)
            except Exception:
                continue                                            # pas un fichier Hyper
            with conn as c:
                for schema in c.catalog.get_schema_names():
                    for t in c.catalog.get_table_names(schema):
                        nom = t.name.unescaped
                        feuille = next((f for p, f in TABLES if nom.startswith(p)), None)
                        if feuille is None or feuille not in feuilles:
                            continue
                        df = feuilles[feuille]
                        d = c.catalog.get_table_definition(t)
                        cols = [x.name.unescaped for x in d.columns]
                        manque = set(cols) - set(df.columns)
                        if manque:
                            raise ValueError(f"Colonnes absentes de la feuille {feuille} : {sorted(manque)}")
                        c.execute_command(f"DELETE FROM {t}")
                        lignes = [[conv(r[n], x.type) for n, x in zip(cols, d.columns)]
                                  for r in df[cols].astype(object).to_dict("records")]
                        with Inserter(c, d) as ins:
                            ins.add_rows(lignes); ins.execute()
                        print(f"[extrait] {nom[:45]:45} <- {feuille} ({len(lignes)} lignes)")
                        maj += 1
    if maj == 0:
        raise RuntimeError("Aucune table d'extrait reconnue dans le classeur.")
    sauvegardes = os.path.join(os.path.dirname(os.path.abspath(excel)), "Sauvegardes")
    os.makedirs(sauvegardes, exist_ok=True)
    base = os.path.splitext(os.path.basename(twbx))[0]
    shutil.copy2(twbx, os.path.join(sauvegardes, f"{base}_{dt.datetime.now():%Y%m%d_%H%M%S}.twbx"))
    nouveau = twbx + ".nouveau"
    with zipfile.ZipFile(nouveau, "w", zipfile.ZIP_DEFLATED) as z:
        for m in membres:
            z.write(os.path.join(tmpdir, m), m)
    os.replace(nouveau, twbx)
    shutil.rmtree(tmpdir, ignore_errors=True)
    print(f"[OK] {maj} table(s) mise(s) à jour dans {twbx}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        main(sys.argv[1], sys.argv[2])
    except PermissionError:
        print("[ÉCHEC] Le classeur est ouvert dans Tableau : fermez-le puis relancez."); sys.exit(1)
    except Exception as e:
        print(f"[ÉCHEC] {e}"); sys.exit(1)
