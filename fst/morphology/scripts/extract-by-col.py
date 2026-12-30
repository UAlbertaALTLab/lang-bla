# from fst/morphology RUN: python3 scripts/extract-by-col.py affixes gloss2 
# or python3 scripts/extract-by-col.py affixes allomorphs
# or python3 scripts//extract-by-col.py stems allomorphs
# used to create a csv that includes only the forms with 2 glosses, or only the forms with allomorphs (column is customizeable)
import sys, os
from glossing_tools import *
import pandas as pd

MORPH_PATH = Path(__file__).resolve().parents[1]


def extractByCol(csv_dir, csv_file, col):
    '''
    given a path to a glossing lookup_csv file (see fst/morphology/glossing/affixes/lookup_csvs/)
    extract only rows that have content in the column {col} to a new csv
    '''

    csv_path = os.path.join(csv_dir, csv_file)

    df = pd.read_csv(csv_path)
    try:
        df = df[df[col].notna()]
    except Exception:
        print(f"WARNING: csv has no column {col}. Unable to extract.")
        return

    col_dir = os.path.join(csv_dir, f"has_{col}")
    if not os.path.exists(col_dir): os.mkdir(col_dir)

    out_filename = csv_file.replace(".csv", f"_{col}.csv")
    out_path = os.path.join(col_dir, out_filename)
    df.to_csv(out_path)



def main():
    folder = sys.argv[1] #e.g. affixes
    col = sys.argv[2] # e.g. gloss2, allomorphs
    # DO NOT OVERWRITE ANYTHING ON THIS PATH
    csv_dir = os.path.join(MORPH_PATH,  "glossing", folder, "lookup_csvs")
    for csv_file in os.listdir(csv_dir):
        if ".csv" in csv_file:
            print(f"Extracting rows with non-null values for {col} from {csv_file}")
            extractByCol(csv_dir, csv_file, col)

main()
