Per ricostruire la pagina: installa `three` ed `esbuild`, poi
`npx esbuild visore.js --bundle --minify --format=iife --global-name=V3 --outfile=js/visore.min.js` e `python monta.py`.
`monta.py` riprende stile, misure e grafici dalla prima versione (`ui_v1.html`, che si aspetta in `../gem/ui.html`).
La pagina include three.js (licenza MIT, https://threejs.org).
