# from fst/morphology RUN:  python3 scripts/insert-pflags.py affixes
# or python3 scripts/insert-pflags.py stems

import sys
import os
from pathlib import Path
from glossing_tools import *

MORPH_PATH = Path(__file__).resolve().parents[1]
DECLARE_FLAGS = False # Adds flag diacritics to multichar_symbols.lexc (must remove previous iteration manually)

def insertFlags(lexc_path, lookup_dict, folder, lexc_file, triggers):
    '''
    lexc_path: str - path to a lexc file that needs glossing pflags added
    lookup_dict: dict -  dictionary linking morphemes to glosses 

    given the path to a lexc file, insert a pflag on the left side of each entry
    flag will contain 1) underlying form of the morpheme and 2) its glossing tag
    '''

    #TODO add gloss3
    glosses_unavail = {}
    flags = {}
    homophones = {}
    exceptions = ["ot", "niit"]
    LEXICON = ""

    with open(lexc_path, 'r') as in_file: 

        out_path = os.path.join(MORPH_PATH, "glossing", folder, lexc_file)

        with open(out_path, 'w') as out_file:  # 'w' truncates the file if it exists

            for line in in_file:

                __, morf, tag, left_side, right_side, continuation = morfsFromLine(line, triggers)

                if "lexicon" in left_side:
                    split_line = left_side.split()
                    LEXICON = split_line[1] # name of the lexicon is the second word

                if morf == "": # if not a contentful line, don't modify it
                    out_file.write(line)  
                    continue

                # if the line does have morphemes in it:

                # look up the gloss(es) for this underlying form in the lookup table
                key = LEXICON  + " + " + tag + " + " + continuation
                
                try: gloss1 = str(lookup_dict[key]['gloss1'])
                except KeyError: gloss1=""
                gloss1 = gloss1.strip()

                try: gloss2 = str(lookup_dict[key]['gloss2'])
                except KeyError: gloss2=""
                gloss2 = gloss2.strip()

                try: gloss3 = str(lookup_dict[key]['gloss3'])
                except KeyError: gloss3=""
                gloss3 = gloss3.strip()            

                # if only one gloss:
                if gloss2 == "" or gloss2 == "nan":

            
                    if gloss1 == "" or gloss1 == "nan":
                        if morf not in glosses_unavail: 
                            glosses_unavail[morf] = 1
                        else:
                            glosses_unavail[morf] = glosses_unavail[morf] + 1
                            
                        gloss1 = morf # if no gloss available, the gloss will be the morpheme itself

                    # create flag
                    flag = f"@P.gloss.{morf}.{gloss1}@"
                    flags[flag] = 0
                    #print(f"morf: {morf}")
                    new_line = flag + left_side + ":" + flag + right_side + "\n"
                    out_file.write(new_line)

                # if we have multiple glosses
                else: 

                    # check if the lexc entries for all copies of this morpheme are the same 
                    try: fst_tags = lookup_dict[key]['fst tag']
                    except KeyError:fst_tags=""

                    try: og_morfs = lookup_dict[key]['original morpheme']
                    except KeyError:og_morfs = ""

                    try: lexicon = lookup_dict[key]['key']
                    except KeyError:lexicon = ""

                    all_entries_same = checkIfAllElemsSame(fst_tags) and checkIfAllElemsSame(og_morfs)

                    if all_entries_same:
                    # if all the tags and morphemes and continuations are the same for this morpheme in the FST, 
                    # then it's safe to just output one line for each unique gloss 
                    
                        # if this is the first time we see the morpheme, add one line to the csv for each gloss
                        if morf not in homophones:  
                              
                            print(f" > Creating two entries for: {morf} (glosses: {gloss1} and {gloss2})")
                            # create flags 
                            flag1 = f"@P.gloss.{morf}.{gloss1}@"
                            flags[flag1] = 0
                            new_line1 = flag1 + left_side + ":" + flag1 + right_side + "\n"
                            flag2 = f"@P.gloss.{morf}.{gloss2}@"
                            flags[flag2] = 0
                            new_line2 = flag2 + left_side + ":" + flag2 + right_side + "\n"

                            # write 2 versions of the line, one with each gloss
                            out_file.write(new_line1)
                            out_file.write(new_line2)   

                            homophones[morf] = "DONE" # this morpheme will be ignored in the future

                        else: # if we've seen this morpheme before, it should be marked as done
                            if homophones[morf] == "DONE": # if it's marked as done, it's taken care of
                                pass
                            else:
                                print("uh oh") #TODO: write this case

                    
                    else:
                    # if all entries aren't the same, this is probably an exception
                        # FOR NOW, we take the first gloss #TODO: write exceptions
                        print(f" > Choosing gloss1 for: {morf} (glosses: {gloss1} and {gloss2})")
                        flag = f"@P.gloss.{morf}.{gloss1}@"
                        flags[flag] = 0
                        new_line = flag + left_side + ":" + flag + right_side + "\n"

                        if morf not in homophones:
                            homophones[morf] = new_line + lexicon
                            out_file.write(new_line)
                        elif new_line + lexicon !=  homophones[morf]: # if it doesn't match the line that's already been created for this morpheme
                            out_file.write(new_line)
                        # if it matches then we don't need to write anything new

                    #TODO: HANDLE GLOSS3                       
                                

    if glosses_unavail: 
        message = f"\n\n {glosses_unavail.keys()}" if len(glosses_unavail) < 50 else f"{len(glosses_unavail)} forms >> see glossing/{folder}/errors for details"
        print(f"\nNOTE: in {lexc_file}, glosses are not available for: {message}\n")

        errors_dir = os.path.join(MORPH_PATH, "glossing", folder, "errors")
        errors_path = os.path.join(errors_dir, f"{lexc_file.replace(".lexc","_errors.csv")}")

        if not os.path.exists(errors_dir):
            os.makedirs(errors_dir)

        with open(errors_path, 'w') as file:
            file.write("morpheme\n")
            for elem in glosses_unavail.keys(): file.write(elem + "\n")
    else:
        print(f"Glosses found for all morphemes in {lexc_file}!")

    return flags


def main():
    folder = sys.argv[1] #e.g. affixes
    path = os.path.join(MORPH_PATH, folder)
    trig_path = os.path.join(MORPH_PATH, "defs/multichars.lexc")
    multichar_path = os.path.join(MORPH_PATH, "defs", "glossing_multichars.lexc")

    triggers = extractTriggers(trig_path)
    listToRegex(triggers)
    
    for lexc_file in os.listdir(path):

        print("\n" + "-"*30) 
        print(f"Adding flag diacritics to {lexc_file}")

        filename = lexc_file.replace(".lexc","")
        csv_path = os.path.join(MORPH_PATH, "glossing", folder, "lookup_csvs", f"{filename}.csv")
        lexc_path = os.path.join(path, lexc_file)

        lookup_dict=loadLookupTable(csv_path)

        flags = insertFlags(lexc_path, lookup_dict, folder, lexc_file, triggers)

        if DECLARE_FLAGS:
            print(f"Adding flags from {lexc_file} to {multichar_path}")
            addFlagsToMultichars(flags, multichar_path, filename)

    if DECLARE_FLAGS:
        print("\n" + "-"*30) 
        print(f"\n NOTE: Make sure to remove any previous iterations of glossing flag diacritics from {multichar_path}")
    
main()