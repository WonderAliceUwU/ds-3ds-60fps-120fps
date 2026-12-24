import sys; sys.path.insert(0,'out')
import w2, beat; w2.V['L1']=beat.B['L1']; w2.V['L3']=beat.B['L3']
import os; os.environ['ST']='thug0'; import w9
w9.main(sys.argv[1].split(','),[int(x) for x in sys.argv[2].split(',')],[('out/new.txt','4')]+([('out/old.txt','4')] if len(sys.argv)>3 else []))
