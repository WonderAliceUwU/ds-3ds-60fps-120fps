from tr import *
B=S+"m_boot.mln"; C=S+"m_class.mln"
R={
"title":(B,"",2.9),
"records":(B,"5.4 RIGHT .1, 6 DOWN .1, 6.6 DOWN .1, 7.2 DOWN .1, 7.8 A .1, 10.4 A .1, 12 RIGHT .1, 13 RIGHT .1, 14 DOWN .1, 15.4 B .1, 17.4 DOWN .1, 18 A .1, 20 RIGHT .1, 21 DOWN .1, 22 A .1, 24 B .1, 26 B .1, 28 B .1",30),
"options":(B,"5.4 RIGHT .1, 6 DOWN .1, 6.6 DOWN .1, 7.2 DOWN .1, 7.6 RIGHT .1, 8.4 A .1, 11.4 DOWN .1, 12.4 DOWN .1, 13.4 DOWN .1, 14.4 A .1, 17.4 RIGHT .1, 18 DOWN .1,19 DOWN .1, 20 A .1, 23 A .1",26),
"emblem":(B,"5.4 RIGHT .1, 6 DOWN .1, 6.6 DOWN .1, 7.2 DOWN .1, 7.6 RIGHT .1, 8.4 A .1, 11.4 DOWN .1, 12 A .1, 14.4 A .1, 17 DOWN .1, 18 DOWN .1,19 A .1, 21 RIGHT .1, 22 A .1, 25 DOWN .1, 26 A .1",30),
"gp":(C,".5 DOWN .1, 1.2 UP .1, 2 A .1, 5 RIGHT .1, 6 DOWN .1, 7 LEFT .1, 8 A .1, 11 RIGHT .1, 13 A .1, 16 RIGHT .1, 17 RIGHT .1, 18 DOWN .1, 19 LEFT .1, 20 LEFT .1, 21 A .1, 24 A .1",44),
"tt":(C,"1 B .1, 3 DOWN .1, 3.6 A .1, 6 A .1, 9 A .1, 12 A .1, 15 A .1, 17.5 DOWN .1, 18 A .1, 20 DOWN .1, 21 A .1, 23 A .1, 25 A .1",30),
"vs":(C,"1 B .1, 3 DOWN .1, 3.5 DOWN .1, 4 A .1, 6.5 RIGHT .1, 7.5 DOWN .1, 8.5 DOWN .1, 9.5 A .1, 12.5 A .1, 15.5 A .1, 18.5 A .1, 21.5 A .1, 24 A .1, 27 A .1",32),
"battle":(C,"1 B .1, 3 DOWN .1, 3.4 DOWN .1, 3.8 DOWN .1, 4.2 A .1, 7 A .1, 10 A .1, 13 A .1, 16 A .1, 19 A .1, 22 A .1, 25 A .1",34),
"mission":(C,"1 B .1, 3 DOWN .1, 3.4 DOWN .1, 3.8 DOWN .1, 4.2 DOWN .1, 4.6 A .1, 7 RIGHT .1, 8 A .1, 11 A .1, 14 A .1, 17 A .1, 20 A .1",30),
}
M=S+"m_char.mln"
R["char"]=(M,".5 RIGHT .1, 1.5 DOWN .1, 2.5 LEFT .1, 3.5 DOWN .1, 4.5 RIGHT .1, 5.5 UP .1, 6.5 LEFT .1",8)
R["char0"]=(M,"",3)
for c in ("figure8","delfino"): 
    R["r_"+c]=(state("gp "+c),"@"+S+f"keys_{c}.txt",12)
for c in ("ta","vs","battle","mission","ghost","replay","rainbow","yoshi_falls","mario_circuit"): 
    R["r_"+c]=(state(c if c in ("ta","vs","battle","mission","ghost","replay") else "gp "+c),"@"+S+f"keys_{c}.txt",25)
R["r_figure8"]=R["r_figure8"][:2]+(25,)
R["fly"]=(S+"m_fly.mln","",8)
R["award"]=(S+"m_award.mln","",28)
R["staff"]=(S+"m_staff.mln","",20)
R["true"]=(S+"m_true.mln","",20)
R["aw0"]=(S+"m_aw0.mln","",20)
R["d4"]=(S+"m_d4.mln","",20)
R["r_pause"]=(state("gp figure8"),"5 A 3, 8 START .1, 9 DOWN .1, 9.5 DOWN .1, 10 UP .1, 10.5 UP .1, 11 A .1, 11.5 A 2, 14 START .1, 15 DOWN .1, 15.6 DOWN .1, 16.2 A .1",20)
R["r_res"]=(S+"m_end_babypark.mln","0 A 5, 11 A .1, 14 A .1, 17 A .1, 20 A .1, 23 A .1",26)
R["r_tares"]=(S+"m_end_ta2.mln","0 A 3, 11 A .1, 14 A .1, 15.5 DOWN .1, 16 DOWN .1, 16.5 UP .1, 17 DOWN .1",19)
R["draw"]=(B,"5.4 RIGHT .1, 6 DOWN .1, 6.6 DOWN .1, 7.2 DOWN .1, 7.6 RIGHT .1, 8.4 A .1, 11.4 DOWN .1, 12 A .1, 13.5 DOWN .1, 14.4 A .1, 17 A .1, 19 A .1, 20 RIGHT .1, 20.6 RIGHT 1, 22 A .5, 23 DOWN 1, 24.5 A .3, 26 START .1",29)
R["sh8"]=(state("gp figure8"),"@"+S+"keys_figure8.txt",6)

R["touch"]=(C,"@"+S+"touch.keys",18)
