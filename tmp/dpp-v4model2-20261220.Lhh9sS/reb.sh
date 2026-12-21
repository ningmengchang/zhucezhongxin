set -e
"$PY" book.py >b.log 2>&1
libreoffice -env:UserInstallation=file://"$W"/losession --headless --convert-to pdf --outdir rendered *.xlsx >lo.log 2>&1
"$PY" diagnose.py >vischeck.log
cat vischeck.log
