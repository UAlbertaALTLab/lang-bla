# from fst/morphology RUN:  python3 scripts/insert-pflags.py affixes
# or python3 scripts/insert-pflags.py stems

import pandas as pd
import sys
import os
from pathlib import Path
import re
from glossing_tools import *

MORPH_PATH = Path(__file__).resolve().parents[1]
WRITE_TO_LEXC = False

def insertFlags(lexc_path, lookup_dict, folder, lexc_file, triggers):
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

                __, clean_morf, __ = morfsFromLine(line, triggers)

                if clean_morf != "":
                    # now look up the gloss for this underlying form in the lookup table
                    try: 
                        gloss = str(lookup_dict[clean_morf])
                    except KeyError:
                        gloss="nan"
            
                    if gloss == "nan" or not gloss:
                        if clean_morf not in glosses_unavail: 
                            glosses_unavail[clean_morf] = 1
                        else:
                            glosses_unavail[clean_morf] = glosses_unavail[clean_morf] + 1
                            
                        gloss = clean_morf # if no gloss available, the gloss will be the morpheme itself

                    
                    flag = f"@P.gloss.{clean_morf}.{gloss}@"
                    #print(f"morf: {clean_morf}")
                    new_line = flag + line
     
                    if WRITE_TO_LEXC: out_file.write(new_line)

                else: # if not a contentful line, don't modify it
                    if WRITE_TO_LEXC: out_file.write(line)                  

    if glosses_unavail: 
        message = f"\n\n {glosses_unavail.keys()}" if len(glosses_unavail) < 50 else f"{len(glosses_unavail)} forms >> see glossing/{folder}/errors for details"
        print(f"\nNOTE: in {lexc_file}, glosses are not available for: {message}")

        errors_dir = os.path.join(MORPH_PATH, "glossing", folder, "errors")
        errors_path = os.path.join(errors_dir, f"{lexc_file.replace(".lexc","_errors.csv")}")

        if not os.path.exists(errors_dir):
            os.makedirs(errors_dir)

        with open(errors_path, 'w') as file:
            file.write("morpheme\n")
            for elem in glosses_unavail.keys(): file.write(elem + "\n")


def main():
    folder = sys.argv[1] #e.g. affixes
    path = os.path.join(MORPH_PATH, folder)
    trig_path = os.path.join(MORPH_PATH, "defs/multichars.lexc")

    triggers = extractTriggers(trig_path)
    listToRegex(triggers)
    
    for lexc_file in os.listdir(path):

        print("\n" + "-"*30) 
        print(f"Adding flag diacritics to {lexc_file}")

        filename = lexc_file.replace(".lexc","")
        csv_path = os.path.join(MORPH_PATH, "glossing", folder, "lookup_csvs", f"{filename}.csv")
        lexc_path = os.path.join(path, lexc_file)

        lookup_dict=loadLookupTable(csv_path)

        insertFlags(lexc_path, lookup_dict, folder, lexc_file, triggers)
    
main()