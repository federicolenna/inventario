# 🚀 Guida al Deploy dell'App Web Inventario

## 📋 Prerequisiti

Prima di iniziare, assicurati di avere:
- Un account GitHub (gratuito)
- Git installato sul tuo computer
- Python 3.8+ installato (per test locale)

---

## 🏠 Test in Locale (opzionale)

Prima di mettere online, puoi testare l'app sul tuo computer:

### 1. Apri il terminale/prompt nella cartella del progetto

### 2. Installa le dipendenze:
```bash
pip install -r requirements.txt
```

### 3. Avvia l'applicazione:
```bash
streamlit run app_web.py
```

L'app si aprirà automaticamente nel browser su http://localhost:8501

---

## 🌐 Deploy su Streamlit Cloud (GRATIS)

### Passaggio 1: Prepara il Repository GitHub

1. **Vai su GitHub** (https://github.com)
2. **Crea un nuovo repository**:
   - Click su "+" in alto a destra → "New repository"
   - Nome: `inventario-magazzino` (o quello che preferisci)
   - Seleziona "Public"
   - Click "Create repository"

3. **Carica i file su GitHub**:
   
   **Opzione A - Via interfaccia web (più semplice):**
   - Nel repository appena creato, click su "uploading an existing file"
   - Trascina questi file:
     - `app_web.py`
     - `inventory_movement_generator.py`
     - `requirements.txt`
   - Click "Commit changes"

   **Opzione B - Via Git (se hai esperienza):**
   ```bash
   git init
   git add app_web.py inventory_movement_generator.py requirements.txt
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/TUO-USERNAME/inventario-magazzino.git
   git push -u origin main
   ```

### Passaggio 2: Deploy su Streamlit Cloud

1. **Vai su Streamlit Cloud**: https://share.streamlit.io

2. **Fai il login** con il tuo account GitHub

3. **Click su "New app"**

4. **Configura il deploy**:
   - Repository: Seleziona `inventario-magazzino` (il tuo repository)
   - Branch: `main`
   - Main file path: `app_web.py`

5. **Click su "Deploy!"**

6. **Attendi qualche minuto** - Streamlit installerà le dipendenze e avvierà l'app

7. **✅ Fatto!** Riceverai un URL tipo: `https://tuoapp-inventario.streamlit.app`

---

## 🔧 Alternative di Deploy

### Opzione 2: Heroku (più controllo)

**Pro**: Più opzioni di configurazione
**Contro**: Più complesso da configurare

### Opzione 3: PythonAnywhere (hosting Python)

**Pro**: Supporto Python nativo
**Contro**: Versione gratuita limitata

### Opzione 4: Railway / Render

**Pro**: Deploy automatico da GitHub
**Contro**: Richiede configurazione Docker

---

## 📱 Come Usare l'App Web

1. **Apri l'URL** della tua app
2. **Carica Giacenze.xlsx** nel primo box
3. **Carica letture.xlsx** nel secondo box
4. **Opzionale**: Imposta data/ora personalizzata
5. **Click su "Elabora File"**
6. **Scarica i file** generati (movements.csv e file_errori.csv)

---

## 🛠️ Aggiornare l'App

Quando vuoi aggiornare il codice:

1. **Modifica i file** sul tuo computer
2. **Carica su GitHub** (via web o git push)
3. **Streamlit Cloud** rileverà automaticamente le modifiche e rifarà il deploy

---

## 🆘 Risoluzione Problemi

### L'app non si avvia
- Controlla che tutti i file siano stati caricati
- Verifica che `requirements.txt` sia presente
- Guarda i log su Streamlit Cloud

### Errore durante l'elaborazione
- Verifica che i file Excel abbiano la struttura corretta
- Controlla la console del browser per errori JavaScript

### L'app è lenta
- Streamlit Cloud gratuito ha risorse limitate
- Per app più veloci considera un piano a pagamento

---

## 📞 Supporto

Se hai problemi:
1. Controlla i log su Streamlit Cloud
2. Verifica che i file Excel siano nel formato corretto
3. Prova prima in locale per debug più facile

---

## 🎯 Prossimi Passi

Una volta che l'app è online:
- ✅ Condividi l'URL con chi deve usarla
- ✅ L'app è accessibile da qualsiasi dispositivo
- ✅ Non serve installare nulla
- ✅ I file vengono elaborati online e scaricati direttamente

**Buon lavoro! 🚀**
