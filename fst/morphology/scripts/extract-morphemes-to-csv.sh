#!/bin/bash

# extract-morphemes-to-csv.sh
# Script to extract the surface form of the lexc to a csv file

# from fst/morphology RUN:   ./scripts/extract-morphemes-to-csv.sh affixes

# after running, manually copy the generated csvs into the lookup_csvs directory

folder=$1

function extractMorfs(){

    echo "extracting morfs from $filepath"

    category="$(echo "$filepath" |  awk -F/ '{print $1}')"
    label="$(echo "$filepath" |  awk -F/ '{print $2}'  | sed -r 's_.lexc__g')"

    mkdir -p glossing/"$category"/generated_csvs

    declare -A morfs # will store one copy of each morpheme
    declare -A spares # in case you want to check the duplicates

    declare -i i=0

    flags='\@\S+\@'
    symbols='[%<^>!=]'

    while IFS='' read -r line; 
    do  
        #to_remove=r'[%<^]|SP|G|POSS|BNF|RCPR|INV|VLV|PRO'

        if [[ $line =~ ^[^\!].+:[^[:space:]].+$ ]] ; then #grab the lines that have :something  (and are not comments) 
            word="$(echo $line |  awk -F: '{print $2}' |  awk '{print $1}')" #     | grab everything after the colon (use colon as sep) | grab the first word afer colon
            filtered="$(echo $word | sed -r 's_'$flags'__g' | sed -r 's_'$symbols'__g'  | sed -r "s_[0-9A-Z]__g")" #   | remove flags  | remove other spec chars | remove numbers & remove capitals
            #todo: not sure if removing capitals is safe option - maybe remove a certain set of multichaar symbols
            if [ "$filtered" != "" ]; then 
                if ! [ -v morfs[$filtered] ] ; then # if it isn't already in the array, then add it
                    morfs[$filtered]=$i
                else
                    spares[$filtered]=$i
                fi
                i+=1    # only increment i if we added to our arrays
            fi 
        fi
         
    done < $filepath

    for key in  ${!morfs[@]} ; 
    do
        echo $key, ${morfs[$key]} >> glossing/tmp.csv
    done
    
    echo "morpheme,gloss" > glossing/"$category"/generated_csvs/"$label".csv

    if test -f glossing/tmp.csv; then
        sort -k2 -n -t, glossing/tmp.csv | cut -d ',' -f1 >> glossing/"$category"/generated_csvs/"$label".csv
        rm glossing/tmp.csv
    fi

}


for filepath in "$folder"/*; 
do
    extractMorfs $filepath
done

