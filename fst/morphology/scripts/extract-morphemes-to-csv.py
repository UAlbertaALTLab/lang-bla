# from fst/morphology RUN: python3 scripts/extract-morphemes-to-csv.py affixes
# or python3 scripts/extract-morphemes-to-csv.py stems
# TODO: make sure necessary directories are created

import sys, os
from pathlib import Path
import pandas as pd
from glossing_tools import *
import re
import numpy as np

MORPH_PATH = Path(__file__).resolve().parents[1]

def extractMorfs(lexc_path, triggers, out_path):
    ''' given the filepath for a lexc. file, extract each unique morpheme to a .csv file 
    in the folder glossing/{affixes/stems}/generated_csvs

    csv will include:
        - morpheme
        - original lexc form of morpheme before `
        - list of glossing tags for morpheme
    '''
    LEXICON = ""
    morfs = {}
    tags = {}    

    with open(lexc_path, 'r') as in_file: 

         i = 0
         for line in in_file:
        
            original_morf, clean_morf, tag, left_side, right_side, continuation = morfsFromLine(line, triggers)

            if "lexicon" in left_side:
                split_line = left_side.split()
                LEXICON = split_line[1] # name of the lexicon is the second word

            if clean_morf != "":

                # check for allomorphs
                allomorphs = []
                if tag in tags:
                    allomorphs = [t for t in tags[tag] if t != clean_morf]

                #key = LEXICON  + " + " + tag + " + " + continuation
                # add to morf dictionary
                if clean_morf not in morfs:
                    morfs[clean_morf] = [i, allomorphs,  [tag], [original_morf], [LEXICON], [continuation], 1] # value is a list of lists
                    # i stores the first index at which this morpheme was found, not any later ones
                else:
                    morfs[clean_morf][1].extend(allomorphs) # allomorph column
                    morfs[clean_morf][2].append(tag) # tag column
                    morfs[clean_morf][3].append(original_morf)   # original morpheme column
                    morfs[clean_morf][4].append(LEXICON) # lexicon and continuation info
                    morfs[clean_morf][5].append(continuation) # continuation from lexc
                    morfs[clean_morf][6] += 1 # count how many times this morpheme appears in the lexc
                i += 1 # only increment if we added to the dict

            # add to tag dicitonary (for finding future allomorphs)
            if tag != "":
                if tag not in tags:
                    tags[tag] = [clean_morf]
                else:
                    if clean_morf not in tags[tag]: tags[tag].append(clean_morf) # add allomorph if not already in the list

    # convert to df
    df = pd.DataFrame.from_dict(morfs, orient='index',columns=["first appearance",  "fst allomorphs", "fst tag", "original morpheme", "lexicon", "continuation", "count"])
    df.index.name = "morpheme"

    if not df.empty:
        # sort dictionary by first appearance
        df = df.sort_values(by='first appearance') 

        # keep only unique instances of fst allomorphs, og morpheme, 
        for category in ["fst allomorphs", "original morpheme"]:
            df[category] = df[category].apply(lambda x: list(dict.fromkeys(x))) # select unique values
            df[category] = df[category].str.join("; ") # remove brackets

        # combine init, person, and psset2 into a single lexicon type (to reduce redundancy)
        if "prefixes" in lexc_path:
            df['lexicon'] = df['lexicon'].apply(combineLexica)

        df = df.explode(['lexicon', 'fst tag', 'continuation'], ignore_index=False)

        # now remove duplicate rows
        df = df.drop_duplicates()

        # create key column
        df['key'] = df[['lexicon', 'fst tag', 'continuation']].agg(' + '.join, axis=1)
    else:
        df['key'] = pd.DataFrame([""])

    # add empty cols
    df[["gloss1",	"gloss2", "gloss3",	"underlying",	"allomorphs",	"variants", "source",	"notes"]] = pd.DataFrame([["", "", "", "", "", "", "", "",]])
    # rearrange cols 
    df = df[["lexicon",	 "fst tag", "continuation", "gloss1",	"gloss2", "gloss3",  "underlying",	"allomorphs", "variants", "source",	"notes", "fst allomorphs",  "original morpheme",  "count", "key"]]
    
    pd.DataFrame.to_csv(df,out_path)

    
def main():
    folder = sys.argv[1] #e.g. affixes
    path = os.path.join(MORPH_PATH, folder)
    trig_path = os.path.join(MORPH_PATH, "defs", "multichars.lexc")
    
    triggers = extractTriggers(trig_path)
 
    for lexc_file in os.listdir(path):

        print("\n" + "-"*30) 
        print(f"Extracting  morphemes from {lexc_file}")
       
        lexc_path = os.path.join(path, lexc_file)
        csv_filename = lexc_file.replace(".lexc","_gen.csv") #TODO: need to create generated csv folder ?

        out_path = os.path.join(MORPH_PATH, "glossing", folder, "generated_csvs", csv_filename)

        extractMorfs(lexc_path, triggers, out_path)

        
main()