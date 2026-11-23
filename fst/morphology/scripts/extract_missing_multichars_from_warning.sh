#!/bin/bash

# extract_warnings.sh

# if fst won't compile due to missing multichar symbols, paste all compile warnings into a txt file (e.g. defs/warnings.txt)

# then, from fst/morphology RUN:
# ./scripts/extract_missing_multichars_from_warning.sh defs/warnings.txt

# missing symbols will be added to multichars.lexc

filepath=$1

all_warnings="$(grep "Warning" "$filepath" | awk '{ print $4 }' | tr -d "'"   )"

declare -A uniq

for warning in $all_warnings; do
    uniq[$warning]=0  # remove duplicates by adding to associative array
done

echo "! Previously missing" >> defs/multichars.lexc
for elem in ${!uniq[@]} ; do  
    echo $elem >> defs/multichars.lexc
done


