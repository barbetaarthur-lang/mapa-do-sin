from diag import *
D=Dia(sys.argv[2] if len(sys.argv)>2 else '2026-12-28'); x=D.monta(int(sys.argv[1])); T=time.time(); r=foto(x,log=1); print('t',round(time.time()-T,1))
