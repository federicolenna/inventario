# 📦 Sistema di Controllo Movimenti Inventario - Web App

Applicazione web per il confronto automatico tra letture di codici a barre e giacenze di magazzino, con generazione di file CSV per correzioni e report errori.

## 🚀 Demo Online

**[Avvia l'Applicazione](https://tua-app.streamlit.app)** _(sostituisci con il tuo URL dopo il deploy)_

## 📋 Funzionalità

- ✅ Upload file Excel (Giacenze e Letture)
- ✅ Elaborazione automatica dei movimenti
- ✅ Validazione giacenze negative
- ✅ Generazione CSV movimenti validi
- ✅ Report errori dettagliato
- ✅ Statistiche in tempo reale
- ✅ Data/ora personalizzabile
- ✅ Interfaccia intuitiva e responsive

## 📸 Screenshot

_(Aggiungi screenshot dell'interfaccia dopo il deploy)_

## 🛠️ Tecnologie

- **Python 3.8+**
- **Streamlit** - Framework web
- **Pandas** - Elaborazione dati
- **OpenPyXL** - Lettura file Excel

## 🏃 Avvio Rapido

### Opzione 1: Usa l'App Online
Visita semplicemente l'URL dell'app e inizia a usarla!

### Opzione 2: Esegui in Locale

1. **Clone del repository**:
```bash
git clone https://github.com/TUO-USERNAME/inventario-magazzino.git
cd inventario-magazzino
```

2. **Installa dipendenze**:
```bash
pip install -r requirements.txt
```

3. **Avvia l'app**:
```bash
streamlit run app_web.py
```

4. **Apri il browser** su http://localhost:8501

## 📖 Come Usare

1. **Carica il file Giacenze.xlsx**
   - Colonna B: Codice a barre
   - Colonna C: Descrizione
   - Colonna F: Giacenza corrente

2. **Carica il file letture.xlsx**
   - Colonna A: Codici a barre scansionati

3. *(Opzionale)* **Imposta data/ora personalizzata**

4. **Click su "Elabora File"**

5. **Scarica i risultati**:
   - `movements.csv` - Movimenti validi
   - `file_errori.csv` - Errori rilevati

## 📊 Logica di Elaborazione

| Condizione | Risultato | Output |
|------------|-----------|--------|
| Giacenza < 0 + Lettura presente | Carico valido | movements.csv |
| Giacenza < 0 senza lettura | Errore | file_errori.csv |
| Giacenza ≥ 0 + Movimento negativo | Scarico valido | movements.csv |
| Giacenza ≥ 0 + Movimento positivo | Carico valido | movements.csv |
| Movimento = 0 | Eliminato | - |
| Codice non trovato | Errore | file_errori.csv |

## 🔧 Configurazione

### File di Configurazione

- `requirements.txt` - Dipendenze Python
- `.streamlit/config.toml` - Configurazione Streamlit
- `app_web.py` - Applicazione principale
- `inventory_movement_generator.py` - Logica di business

### Variabili Ambiente (opzionali)

Nessuna configurazione richiesta per l'uso standard.

## 📦 Deploy

### Streamlit Cloud (Consigliato - Gratuito)

1. Fork questo repository
2. Vai su [share.streamlit.io](https://share.streamlit.io)
3. Connetti il tuo account GitHub
4. Seleziona il repository e branch
5. Click su "Deploy"

Vedi [GUIDA_DEPLOY.md](GUIDA_DEPLOY.md) per istruzioni dettagliate.

### Altre Piattaforme

- Heroku
- Railway
- Render
- PythonAnywhere

## 🤝 Contributi

I contributi sono benvenuti! Se vuoi migliorare l'app:

1. Fork il progetto
2. Crea un branch (`git checkout -b feature/NuovaFunzionalita`)
3. Commit le modifiche (`git commit -m 'Aggiunge nuova funzionalità'`)
4. Push al branch (`git push origin feature/NuovaFunzionalita`)
5. Apri una Pull Request

## 📝 Licenza

Questo progetto è open source e disponibile sotto licenza MIT.

## 📧 Contatti

Per domande o supporto:
- Apri una [Issue](https://github.com/TUO-USERNAME/inventario-magazzino/issues)
- Email: tua-email@example.com

## 🙏 Ringraziamenti

Sviluppato per semplificare la gestione dell'inventario di magazzino.

---

**Made with ❤️ using Streamlit**
