cd LAVORO/pdf && ../venv/bin/python mk4.py || exit 1
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
"$C" --headless=new --disable-gpu --user-data-dir="$PWD/prof2" --allow-file-access-from-files --window-size=1300,900 --virtual-time-budget=4000 --dump-dom "file://$PWD/chk.html" 2>/dev/null | grep -o "TROPPO.*FINE" &
"$C" --headless=new --disable-gpu --user-data-dir="$PWD/prof" --allow-file-access-from-files --no-pdf-header-footer --print-to-pdf="$PWD/base4.pdf" "file://$PWD/doc.html" 2>&1 | grep -i written
wait
../venv/bin/python -c "
from pypdf import PdfWriter,PdfReader
w=PdfWriter()
for p in('base4.pdf','../web/csx15.pdf'):
    for g in PdfReader(p).pages: w.add_page(g)
w.add_metadata({'/Title':'Cassa a gamma intera per Master Audio CSX15, versione 4'}); w.write('out4.pdf'); print(len(w.pages),'pagine')"
rm -f q-*.png; pdftoppm -r 75 -png out4.pdf q; ../venv/bin/python -c "
from PIL import Image;import glob
L=[Image.open(x) for x in sorted(glob.glob('q-*.png'))]
for k in range(0,len(L),6):
    c=Image.new('RGB',(1770,1890),'#888')
    for i,m in enumerate(L[k:k+6]): c.paste(m,((i%2)*887,(i//2)*631))
    c.save(f's4_{k//6}.png')"
