# Cassa CSX15

Cassa a gamma intera per il coassiale da 15" Master Audio CSX15, da usare da sola e senza subwoofer. Guscio simmetrico a otto facce in multistrato di betulla, inclinato di 9°, rivestito in moquette nera, con griglia e maniglie incassate.

![Cassa CSX15](render/fronte-con-griglia.png)

**Versione 4.2.** Le prestazioni sono simulate, non ancora misurate.

| | |
|---|---|
| Ingombro | 490 × 613 × 577 mm |
| Volume netto | circa 73 L |
| Accordo reflex | 50 Hz |
| Bassi con filtri DSP | −3 dB a 50 Hz, −6 dB a 45 Hz |
| Livello massimo calcolato a 1 m | circa 116 dB a 60 Hz, 121 dB a 100 Hz |
| Limitatore | 28 V |
| Peso stimato | circa 30 kg |

## Dove trovare le cose

| Percorso | Contenuto |
|---|---|
| `Progetto-CSX15-pubblico.pdf` | Il progetto completo: disegni, materiali, montaggio, test e motivi delle scelte |
| `Cassa-CSX15-v4.2-finale.f3d` / `.step` | Modello 3D della cassa finita |
| `Cassa-CSX15-v4.2-pannelli-da-tagliare.step` | Pezzi separati, prima della stondatura |
| `pacchetto-falegname/` | DXF, sagome 1:1, scheda di taglio e richiesta di preventivo |
| `gemello-digitale/` | Pagina interattiva da aprire nel browser, anche senza rete: modello 3D animato e smontabile, modifiche e suggerimenti, confronto tra configurazioni, prova in stanza, ascolto, misure |
| `altoparlante/` | Il CSX15 ricostruito in 3D (`.step`, `.glb`), la cassa completa per Fusion 360 e gli script |
| `realta-aumentata/` | Modelli per vedere la cassa nella stanza con iPhone e Android |
| `render/` | Immagini realistiche |
| `video/` | Video di montaggio di 78 secondi, dal foglio di legno alla cassa finita |
| `tavole/` | Otto tavole in stile cianografia, ricavate dai solidi CAD: PDF vettoriale e immagini |
| `simulazione-3D/` | Script di calcolo e, in `dati/`, i risultati |
| `sorgenti-pdf/` | Script che genera il PDF |
| [Pagina del produttore](https://www.masteraudionline.com/Prodotto/csx15/) | Scheda originale dell'altoparlante, non inclusa qui |
| `versioni-precedenti/` | Versioni superate, da non usare per tagliare |

## L'altoparlante in 3D

![Altoparlante visto da dietro](render/altoparlante-dietro.png)

![Tavola della sezione](tavole/2-sezione.png)

È una ricostruzione non ufficiale: rispetta le quote della scheda e ricava le altre dalle foto del prodotto. L'interno del magnete è uno schema. Prima di forare vale la misura sull'altoparlante vero. Master Audio e CSX15 sono nomi del produttore, che non è coinvolto in questo progetto.

## Prima di tagliare il legno

- [ ] Altoparlante, amplificatore e DSP definiti
- [ ] Parametri dell'altoparlante misurati e inseriti nel gemello digitale
- [ ] Maniglie, presa e altoparlante in mano, per confermare i fori
- [ ] Spessore reale del multistrato misurato
- [ ] Angoli provati su listelli di scarto

## Note sugli script

Gli script sono quelli usati durante il progetto e usano `LAVORO` come segnaposto della cartella di lavoro: per rieseguirli va sostituito. Le mesh pesanti non sono incluse, perché si rigenerano da Fusion 360 con `simulazione-3D/fus6.py`.
