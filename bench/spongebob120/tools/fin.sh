#!/bin/zsh
# fin.sh seed steps: the 20 areas, room, town and menus: patch against original, and original x2 against x4; 6 at a time
one(){ ./py mk.py $1 $2 $3 >o/fp_$1 2>&1; OO=1 ./py mk.py $1 $2 $3 >o/fo_$1 2>&1; }
i=0; for a in room town menu lang lv{GooLagoon,ResidentialArea,RestaurantArea,JellyfishFields,ManrayLevel,IndustrialArea,KelpForest,RockBottom,BoatingSchoolCourse,KrustyKrab,JumboShrimpLevel,DirtyBubbleLevel,OldFactory,MermaLair,SandysTreeDome,BusStation,KelpClearing,PlanktonsLab,BoatingSchool,JellyfishGrotto}; do one $a $1 $2 & i=$((i+1)); [ $((i%6)) = 0 ] && wait; done; wait
