# ⚡ Quick Start - Test in Locale

Guida rapida per testare l'applicazione sul tuo computer in 3 minuti.

## 📋 Requisiti

- Python 3.8 o superiore installato
- I file del progetto scaricati

## 🚀 Passi

### 1. Apri il Terminale/Prompt

**Windows:**
- Premi `Win + R`
- Digita `cmd` e premi Invio
- Naviga alla cartella del progetto: `cd C:\percorso\al\progetto`

**Mac/Linux:**
- Apri il Terminale
- Naviga alla cartella: `cd /percorso/al/progetto`

### 2. Installa le Dipendenze

Copia e incolla questo comando:

```bash
pip install streamlit pandas openpyxl
```

Attendi che finisca l'installazione (circa 1-2 minuti).

### 3. Avvia l'App

```bash
streamlit run app_web.py
```

### 4. Usa l'App

Il browser si aprirà automaticamente su `http://localhost:8501`

Se non si apre, apri manualmente il browser e vai su quell'indirizzo.

## 🎯 Test dell'App

1. **Carica i file di esempio** dalla cartella `input/`:
   - Giacenze.xlsx
   - letture.xlsx

2. **Click su "Elabora File"**

3. **Scarica i risultati**:
   - movements.csv
   - file_errori.csv

## 🛑 Fermare l'App

Nel terminale, premi `Ctrl + C`

## ❓ Problemi Comuni

### "Python non è riconosciuto"
- Installa Python da python.org
- Durante l'installazione, seleziona "Add Python to PATH"

### "streamlit: comando non trovato"
Prova:
```bash
python -m pip install streamlit pandas openpyxl
python -m streamlit run app_web.py
```

### L'app non si apre nel browser
Apri manualmente: http://localhost:8501

### Errore durante l'elaborazione
- Verifica che i file Excel abbiano la struttura corretta
- Controlla che non ci siano celle unite o formattazioni strane

## 📞 Aiuto

Se hai problemi, controlla:
1. La versione di Python: `python --version` (deve essere 3.8+)
2. I log nel terminale per messaggi di errore
3. La GUIDA_DEPLOY.md per informazioni più dettagliate

---

**Tutto fatto! L'app è pronta per il test** 🎉
