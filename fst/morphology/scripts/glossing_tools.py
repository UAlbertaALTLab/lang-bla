import pandas as pd
from pathlib import Path
import re

def listToRegex(lst):
    '''convert list of str into regex pattern r'str1 | str2 | str3' '''
    lst_re = ""
    for i,str in enumerate(lst):
        if i < len(lst)-1:
            lst_re = lst_re + str + "|"
        else:
            lst_re = lst_re + str

    lst_re = lst_re.replace("^", '\\^')

    return lst_re

def extractTriggers(mulitchars_path):
    '''
    given a path to multichars.lexc, extract all triggers found in underlying forms
    (triggers take the form %^XXX) 
    returns list of str
    '''
    with open(mulitchars_path, 'r') as file:
        text = file.read()
        trigger_re = r'%\^[A-Z]+'
        triggers = re.findall(trigger_re, text)

    return triggers


def addFlagsToMultichars(flags, multichar_path, filename):
    '''
    given a list of flag diacritics, add them to the multichar_symbols
    '''
    with open(multichar_path, 'a') as out_file:
        out_file.write(f"\n\n ! Flag diacritics for glossing {filename}")
        for flag in flags:
            out_file.write(f"\n{flag}")


def loadLookupTable(csv_path):
    '''
    given a path to a morpheme-lookup csv, load the csv to a pandas df
    returns dict with str values and dict keys: {'morpheme': {'gloss1': 'a', 'gloss2': 'b'}}
    '''
    if Path(csv_path).exists():
        try: 
            lookup_table = pd.read_csv(csv_path)
        except Exception as e:
            print(f"WARNING: unable to open lookup csv at {csv_path} - check for unknown characters")
            return {}

    else:
        print(f"WARNING: no lookup csv exists at {csv_path}")
        return {}

    lookup_table['morpheme'] = lookup_table['morpheme'] + lookup_table['key']
    lookup_table = lookup_table[['morpheme','gloss1','gloss2', 'fst tag', 'original morpheme', 'continuation', 'lexicon+continuation']] 
    lookup_table = lookup_table.set_index(['morpheme'])
    lookup_dict = lookup_table.to_dict(orient='index')

    return lookup_dict



def morfsFromLine(line, triggers):
    '''
    given a line from a .lexc file, extract the underlying morpheme, 
    cleaned version of underlying morpheme, and surface-level tag
    returns: original_morf, clean_morf, clean_tag (strings)
    '''

    contentful_line_re = r'[^\!].+:\S.+' # line doesn't start with ! and includes :something (no space after colon)
    flags_re = r'\@\S+\@'
    triggers_re = listToRegex(triggers)
    symbols_re=r'[%<^>!=0-9G:]' # including mysterious line-ending G here - okay to remove bc no G in Blackfoot

    original_morf=""
    clean_morf = ""
    clean_tag = ""
    left_side = ""
    right_side = ""
    continuation = ""

    if "LEXICON" in line:
        left_side = line.lower()
    
    # extract underlying morphemes from lexc
    match = re.match(contentful_line_re, line) 
    if match:
        split  = match[0].split(":", 1) 
        left_side = split[0]
        right_side = split[1] # grab everything after the colon

        original_morf = right_side.split()[0]  # grab first word after the colon 
        continuation = right_side.split()[1].lower()
        morf = re.sub(flags_re, r"", original_morf)
        morf = re.sub(triggers_re, r"", morf)
        clean_morf = re.sub(symbols_re, r"", morf) # remove flag diacritics and symbols 

        tag = re.sub(flags_re, r"", left_side)
        clean_tag = tag.replace("+", "")

    return original_morf, clean_morf, clean_tag, left_side, right_side, continuation


def checkIfAllElemsSame(string):
    '''
    take a string separated by semicolons (the format seen in lookup_csvs) and check if all elements in the "list"
    are the same
    '''
    assert isinstance(str, string)
    lst = str(string).split(";")

    if len(lst) == 1: 
        return True

    new_lst = []
    for elem in lst: 
        new_lst.append(elem.strip())
    
    if len(set(new_lst)) == 1:
        return True
    return False

def combineLexica(lst):
    '''
    helper function for combining init_prestems, pers_prestems, and psset1/2 labels
    when processing lexicon information
    '''
    assert isinstance(lst, list)

    to_combine = ["init_prestems", "pers_prestems", "psset1", "psset2"]
    found = [elem for elem in to_combine if elem in lst]
    if not found:
        return lst

    res = []
    combined = ", ".join(found)

    for elem in lst:
        res.append(combined) if elem in to_combine else res.append(elem)
        
    return res
