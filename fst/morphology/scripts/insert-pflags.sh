#!/bin/bash

# insert-pflags.sh

# Script to insert p flags into lexc for inflectional morphemes
# p flags will contain the same content as the morpheme

# expected input: a folder containing lexc files
# example: from fst/morphology run:
### ./scripts/insert-pflags.sh affixes  

folder=$1



function insertFlags(){
    echo "adding flag diacritics to $filepath"

    mkdir -p glossing/affixes && mkdir -p glossing/stems && 
        touch glossing/"$filepath"
    
    folder="$(echo "$filepath" |  awk -F/ '{print $1}')"
    filename="$(echo "$filepath" |  awk -F/ '{print $2}' | sed -r 's_.lexc__g')"
    csv_path="glossing/$folder/lookup_csvs/$filename.csv"


    # LOAD LOOKUP TABLE
    declare -A lookup_table

    while IFS=',' read -r morpheme gloss; do
        gloss=$(echo $gloss) # ok something is crazy about the way it's coming out of the csv
        #flag="@P.gloss.$gloss@" # maybe need to use tsv?? maybe thats why antti did that
        echo "g $gloss a"
        lookup_table[$morpheme]=$gloss
    done < $csv_path


    # INSERT FLAGS 
    flags='\@\S+\@'
    symbols='[%<^>!=]' 

    while IFS='' read -r line; do

        if [[ $line =~ ^[^\!].+:[^[:space:]].+$  ]]; then #grab the lines that have :something (and are not comments)
            word="$(echo $line |  awk -F: '{print $2}' |  awk '{print $1}')" #     | grab everything after the colon | grab the first word afer colon
            filtered="$(echo $word | sed -r 's_'$flags'__g' | sed -r 's_'$symbols'__g'  | sed -r "s_[0-9A-Z]__g")" #   | remove flags  | remove other spec chars | remove numbers & capitals
            #todo: not sure if removing capitals is a safe option - should probably remove multichar symbols instead

            if [[ $filtered != "" ]]; then
                # now look up the filtered underlying form in the corresponding morpheme lookup csv
                gloss=${lookup_table[${filtered}]}
                gloss="$(echo $gloss)" # something insane is going on with the type of gloss

                flag="@P.gloss.$filtered.$gloss@"  # create the new flag diacritic
                new_line="$flag$line"
                echo $new_line >> "glossing/$filepath"
            fi

        else  # non contentful lines don't need to be modified
            echo $line >> "glossing/$filepath"
        fi
        
    done < $filepath
}


for filepath in "$folder"/*; 
do
    insertFlags $filepath
done

