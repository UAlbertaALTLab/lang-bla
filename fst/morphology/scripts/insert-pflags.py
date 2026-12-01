# from fst/morphology RUN:  python3 scripts/pflag-helper.py affixes
# or python3 scripts/insert-pflags.py stems

import pandas as pd
import sys
import os
from pathlib import Path
import re

MORPH_PATH = Path(__file__).resolve().parents[1]

def insertFlags(lexc_path, lookup_dict, folder, lexc_file):
    '''
    lexc_path: str - path to a lexc file that needs glossing pflags added
    lookup_dict: dict -  dictionary linking morphemes to glosses 

    given the path to a lexc file, insert a pflag on the left side of each entry
    flag will contain 1) underlying form of the morpheme and 2) its glossing tag
    '''
    glosses_unavail = {}

    with open(lexc_path, 'r') as in_file: 

        out_path = os.path.join(MORPH_PATH, "glossing", folder, lexc_file)

        with open(out_path, 'w') as out_file:  # 'w' truncates the file if it exists

            for line in in_file:
                contentful_line_re = r'[^\!].+:\S.+' # line doesn't start with ! and includes :something (no space after colon)
                flags_re=r'\@\S+\@'
                symbols_re=r'[%<^>!=0-9A-Z]' 

                morf=""

                # extract underlying morphemes from lexc
                match = re.match(contentful_line_re, line) 
                if match:
                    right_side = match[0].split(":")[1] # grab everything after the colon
                    morf = right_side.split()[0]  # grab first word after the colon
                    
                    morf = re.sub(flags_re, r"", morf)
                    morf = re.sub(symbols_re, r"", morf) # remove flag diacritics and symbols 
                if morf != "":
                    # now look up the gloss for this underlying form in the lookup table
                    try: 
                        gloss = str(lookup_dict[morf])
                    except KeyError:
                        gloss="nan"

                    if gloss == "nan" or not gloss:
                        if morf not in glosses_unavail: 
                            glosses_unavail[morf] = 1
                        else:
                            glosses_unavail[morf] = glosses_unavail[morf] + 1
                           
                        gloss = morf

                    flag = f"@P.gloss.{morf}.{gloss}@"
                    new_line = flag + line
                    out_file.write(new_line)

                else: # if not a contentful line, don't modify it
                    out_file.write(line)


            

    if glosses_unavail: 
        message = f"\n\n {glosses_unavail.keys()}" if len(glosses_unavail) < 50 else f"{len(glosses_unavail)} forms >> see glossing/{folder}/errors for details"
        print(f"NOTE: in {lexc_file}, glosses are not available for: {message}")

        errors_dir = os.path.join(MORPH_PATH, "glossing", folder, "errors")
        errors_path = os.path.join(errors_dir, f"{lexc_file.replace(".lexc","_errors.csv")}")

        if not os.path.exists(errors_dir):
            os.makedirs(errors_dir)

        with open(errors_path, 'w') as file:
            file.write("morpheme\n")
            for elem in glosses_unavail.keys(): file.write(elem + "\n")



def loadLookupTable(csv_path):
    '''
    given a path to a morpheme-lookup csv, load the csv to a pandas df
    returns df 
    '''
    if Path(csv_path).exists():
        lookup_table = pd.read_csv(csv_path)
        lookup_dict = pd.Series(lookup_table['gloss'].values,index=lookup_table['morpheme']).to_dict()
    else:
        print(f"WARNING: no lookup csv exists at {csv_path}")
        lookup_dict={}
        
    return lookup_dict


def main():
    folder = sys.argv[1] #e.g. affixes
    path = os.path.join(MORPH_PATH, folder)
   
    for lexc_file in os.listdir(path):

        print("\n" + "-"*30) 
        print(f"Adding flag diacritics to {lexc_file}")

        filename = lexc_file.replace(".lexc","")
        csv_path = os.path.join(MORPH_PATH, "glossing", folder, "lookup_csvs", f"{filename}.csv")
        lexc_path = os.path.join(path, lexc_file)

        lookup_dict=loadLookupTable(csv_path)

        insertFlags(lexc_path, lookup_dict, folder, lexc_file)

main()