h=open("ui.html").read().replace("/*MODELLO*/",open("modello.js").read()); open("gemello.html","w").write(h); print(len(h))
