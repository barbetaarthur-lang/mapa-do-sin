sudo apt-get install -y -qq poppler-utils >/dev/null 2>&1
time python3 atualizador/precos.py; ls -la data/precos.json; time python3 atualizador/precos.py; git add -f data/precos.json
for d in 2026-10-26 2026-10-05 2026-12-23 2026-07-29; do echo "-- $d"; HOJE=$d python3 - <<'P'
import sys,os; sys.path.insert(0,'atualizador'); import precos as p
P={}; p.decomp(P,p.dia_(os.environ['HOJE'])); print(P.get('dec')); print(P['sem'][-3:])
P
done
