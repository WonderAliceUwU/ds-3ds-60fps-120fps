export G=$1; sh ./py shake.py $2; sh ./py costm.py $2 | grep work
