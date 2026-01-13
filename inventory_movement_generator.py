#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema di Controllo Movimenti Inventario
Confronta letture codici a barre con giacenze di magazzino
Genera CSV per movimenti validi ed errori
"""

import pandas as pd
import csv
from collections import Counter
import sys
import os


class InventoryMovementGenerator:
    """Generatore di movimenti inventario con validazione"""

    def __init__(self, giacenze_file, letture_file, output_movements, output_errors, custom_datetime=None):
        self.giacenze_file = giacenze_file
        self.letture_file = letture_file
        self.output_movements = output_movements
        self.output_errors = output_errors
        self.custom_datetime = custom_datetime  # Data/ora personalizzata opzionale

        # Statistiche
        self.stats = {
            'totale_letture': 0,
            'movimenti_validi': 0,  # Include sia carichi (+) che scarichi (-)
            'errori_totali': 0,
            'giacenze_negative': 0,
            'codici_non_trovati': 0,
            'nessuna_lettura': 0,  # Codici in giacenze ma senza letture (giacenza != 0)
            'codici_non_movimentati': 0,  # Codici in giacenze senza letture (giacenza = 0)
            'righe_eliminate': 0
        }
    
    def leggi_giacenze(self):
        """Legge il file giacenze.xlsx e crea dizionario codice->dati"""
        print(f"Lettura file giacenze: {self.giacenze_file}")
        
        try:
            df = pd.read_excel(self.giacenze_file)
            
            # Verifica colonne necessarie
            required_cols = ['Unnamed: 1', 'Unnamed: 2', 'Unnamed: 5']  # B, C, F (0-indexed)
            
            # Rinomina colonne per facilità
            df.columns = df.columns.astype(str)
            
            # Leggi le colonne corrette (B=1, C=2, F=5 in 0-indexed)
            giacenze_dict = {}
            
            for idx, row in df.iterrows():
                # Salta solo righe vuote (header già gestito da pandas)
                if pd.isna(row.iloc[1]):
                    continue

                # Converti codice barre rimuovendo decimali se presente
                try:
                    codice_barre = str(int(float(row.iloc[1]))).strip()  # Colonna B
                except (ValueError, TypeError):
                    codice_barre = str(row.iloc[1]).strip()

                descrizione = str(row.iloc[2]).strip() if not pd.isna(row.iloc[2]) else ""  # Colonna C
                
                try:
                    giacenza = float(row.iloc[5]) if not pd.isna(row.iloc[5]) else 0  # Colonna F
                except (ValueError, TypeError):
                    giacenza = 0
                
                giacenze_dict[codice_barre] = {
                    'descrizione': descrizione,
                    'giacenza': giacenza
                }
            
            print(f"OK - Caricate {len(giacenze_dict)} giacenze")
            return giacenze_dict

        except FileNotFoundError:
            print(f"ERRORE: File {self.giacenze_file} non trovato")
            sys.exit(1)
        except Exception as e:
            print(f"ERRORE durante lettura giacenze: {e}")
            sys.exit(1)
    
    def leggi_letture(self):
        """Legge il file letture.xlsx e conta le occorrenze"""
        print(f"Lettura file letture: {self.letture_file}")
        
        try:
            df = pd.read_excel(self.letture_file)
            
            # Estrai colonna A (codici a barre)
            codici = []
            for idx, row in df.iterrows():
                # Header già gestito da pandas, non saltare righe
                codice = row.iloc[0]  # Colonna A
                if not pd.isna(codice):
                    # Converti codice rimuovendo decimali se presente
                    try:
                        codici.append(str(int(float(codice))).strip())
                    except (ValueError, TypeError):
                        codici.append(str(codice).strip())
            
            # Conta occorrenze
            conteggio = Counter(codici)
            self.stats['totale_letture'] = sum(conteggio.values())
            
            print(f"OK - Elaborate {self.stats['totale_letture']} letture")
            print(f"OK - Codici univoci: {len(conteggio)}")
            return conteggio

        except FileNotFoundError:
            print(f"ERRORE: File {self.letture_file} non trovato")
            sys.exit(1)
        except Exception as e:
            print(f"ERRORE durante lettura letture: {e}")
            sys.exit(1)
    
    def valida_movimento(self, codice, conteggio, giacenze_dict):
        """
        Valida un movimento secondo le regole di business AGGIORNATE

        NUOVE REGOLE:
        1. Giacenza negativa → ERRORE (sempre)
        2. Giacenza positiva + Movimento negativo → VALIDO (scarico in movements.csv)
        3. Giacenza positiva + Movimento positivo → VALIDO (carico in movements.csv)
        4. Giacenza positiva + Movimento = 0 → ELIMINA
        5. Codice non trovato → ERRORE

        Returns:
            tuple: (is_valid, movimento, risultato, tipo_errore, descrizione)
        """

        # Codice non trovato in giacenze
        if codice not in giacenze_dict:
            self.stats['codici_non_trovati'] += 1
            return (False, conteggio, "ERRORE", "codice_non_trovato", "Codice non trovato in giacenze")

        giacenza = giacenze_dict[codice]['giacenza']
        descrizione = giacenze_dict[codice]['descrizione']

        # Calcolo movimento con logica diversa per giacenze negative
        if giacenza < 0:
            # Giacenza negativa + Lettura: somma valori assoluti (CARICO VALIDO)
            # Es: giacenza=-1, conteggio=1 → movimento = abs(-1) + 1 = 1 + 1 = +2
            # Es: giacenza=-2, conteggio=5 → movimento = abs(-2) + 5 = 2 + 5 = +7
            movimento = abs(giacenza) + conteggio
            # NON è più un errore se c'è una lettura! Va in movements.csv come carico
        else:
            # Giacenza positiva o zero: movimento normale
            # Es: giacenza=10, conteggio=8 → movimento = 8-10 = -2
            movimento = conteggio - giacenza

        # REGOLA 2 & 3: Giacenza positiva/zero + Movimento negativo -> VALIDO (scarico)
        if movimento < 0:
            self.stats['movimenti_validi'] += 1
            return (True, movimento, "SCARICO", None, descrizione)

        # REGOLA 4: Movimento zero -> eliminare
        if movimento == 0:
            self.stats['righe_eliminate'] += 1
            return (None, movimento, "NESSUNO", "eliminare", descrizione)

        # REGOLA 3: Movimento positivo -> valido (carico)
        if movimento > 0:
            self.stats['movimenti_validi'] += 1
            return (True, movimento, "CARICO", None, descrizione)

        return (False, movimento, "ERRORE", "errore_generico", descrizione)
    
    def genera_csv_output(self, conteggi, giacenze_dict):
        """Genera i file CSV di output"""
        print("\nGenerazione file CSV...")

        movimenti_validi = []
        errori = []
        eliminate = []

        # Elabora ogni codice scansionato
        for codice, conteggio in sorted(conteggi.items()):
            is_valid, movimento, risultato, tipo_errore, descrizione = \
                self.valida_movimento(codice, conteggio, giacenze_dict)

            giacenza = giacenze_dict[codice]['giacenza'] if codice in giacenze_dict else 0

            riga = {
                'codice': codice,
                'Letture': conteggio,
                'giacenza': giacenza,
                'movimento': movimento,
                'risultato': risultato,
                'descrizione': descrizione
            }

            if is_valid is True:
                # Movimento valido
                movimenti_validi.append(riga)
            elif is_valid is False:
                # Errore
                riga['tipo_errore'] = tipo_errore
                errori.append(riga)
                self.stats['errori_totali'] += 1
            else:
                # is_valid is None -> eliminare (movimento = 0)
                eliminate.append(riga)

        # NUOVO: Verifica codici in giacenze ma senza letture
        # Controlla ogni codice nelle giacenze
        codici_mancanti = 0
        codici_non_movimentati = 0
        giacenze_negative_senza_letture = 0
        for codice, dati_giacenza in sorted(giacenze_dict.items()):
            # Se il codice non è stato scansionato (non è in conteggi)
            if codice not in conteggi:
                giacenza = dati_giacenza['giacenza']

                # Determina tipo errore in base alla giacenza
                if giacenza < 0:
                    # Giacenza negativa senza lettura = errore giacenza negativa
                    tipo_errore = 'giacenza_negativa'
                    giacenze_negative_senza_letture += 1
                elif giacenza == 0:
                    # Giacenza 0 e nessuna lettura = codice non movimentato
                    tipo_errore = 'codice_non_movimentato'
                    codici_non_movimentati += 1
                else:
                    # Giacenza > 0 e nessuna lettura = articolo mancante
                    tipo_errore = 'nessuna_lettura'
                    codici_mancanti += 1

                # Crea errore
                riga_errore = {
                    'codice': codice,
                    'Letture': 0,  # Nessuna lettura
                    'giacenza': giacenza,
                    'movimento': 0,  # Nessun movimento calcolabile
                    'risultato': 'ERRORE',
                    'descrizione': dati_giacenza['descrizione'],
                    'tipo_errore': tipo_errore
                }
                errori.append(riga_errore)
                self.stats['errori_totali'] += 1

        # Aggiorna statistiche con nuovi tipi errore
        if codici_mancanti > 0:
            self.stats['nessuna_lettura'] = codici_mancanti
            print(f"   ATTENZIONE: {codici_mancanti} codici in giacenze senza letture")
        if codici_non_movimentati > 0:
            self.stats['codici_non_movimentati'] = codici_non_movimentati
            print(f"   ATTENZIONE: {codici_non_movimentati} codici non movimentati (giacenza=0)")
        if giacenze_negative_senza_letture > 0:
            self.stats['giacenze_negative'] += giacenze_negative_senza_letture
            print(f"   ATTENZIONE: {giacenze_negative_senza_letture} giacenze negative senza letture")

        # Scrivi movements.csv (con split automatico se > 350 righe)
        self._scrivi_csv(self.output_movements, movimenti_validi, include_errore=False)

        # Scrivi file_errori.csv
        self._scrivi_csv(self.output_errors, errori, include_errore=True)

        # Scrivi file_errori.html
        self._scrivi_html_errori(errori)

        # Scrivi file eliminate.csv (solo per test)
        self._scrivi_csv_eliminate(eliminate)

        print(f"OK - Creato: {self.output_errors} ({len(errori)} righe)")
        print(f"OK - Creato: output/file_errori.html ({len(errori)} righe)")
        print(f"OK - Creato: output/eliminate_test.csv ({len(eliminate)} righe) - solo per test")
    
    def _scrivi_csv(self, filename, righe, include_errore=False):
        """Scrive un file CSV con split automatico ogni 350 righe per movements"""
        MAX_RIGHE_PER_FILE = 350

        if include_errore:
            # File errori mantiene il formato originale (nessuno split)
            if not righe:
                with open(filename, 'w', encoding='utf-8', newline='') as f:
                    fieldnames = ['codice', 'Letture', 'giacenza', 'movimento', 'risultato', 'descrizione', 'tipo_errore']
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                return

            with open(filename, 'w', encoding='utf-8', newline='') as f:
                fieldnames = ['codice', 'Letture', 'giacenza', 'movimento', 'risultato', 'descrizione', 'tipo_errore']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(righe)
        else:
            # File movements con formato specifico richiesto e split automatico
            from datetime import datetime

            if not righe:
                with open(filename, 'w', encoding='utf-8', newline='') as f:
                    fieldnames = ['Id / Barcode di Vendita', 'Data', 'Tipo', 'Quantità', 'Costo', 'Note']
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                return

            # Converti tutte le righe nel nuovo formato
            # Usa data personalizzata se fornita, altrimenti usa data corrente
            if self.custom_datetime:
                data_corrente = self.custom_datetime
            else:
                data_corrente = datetime.now().strftime('%Y-%m-%d %H:%M')
            righe_convertite = []
            for riga in righe:
                nuova_riga = {
                    'Id / Barcode di Vendita': riga['codice'],
                    'Data': data_corrente,
                    'Tipo': 'CORRECTION',
                    'Quantità': int(riga['movimento']),
                    'Costo': '',
                    'Note': 'warehouse correction'
                }
                righe_convertite.append(nuova_riga)

            # Split in file da MAX_RIGHE_PER_FILE righe ciascuno
            num_file = 0
            for i in range(0, len(righe_convertite), MAX_RIGHE_PER_FILE):
                chunk = righe_convertite[i:i + MAX_RIGHE_PER_FILE]

                # Determina nome file
                if num_file == 0:
                    current_filename = filename
                else:
                    # movements.csv -> movements(1).csv, movements(2).csv, etc.
                    base = filename.rsplit('.', 1)[0]
                    ext = filename.rsplit('.', 1)[1] if '.' in filename else 'csv'
                    current_filename = f"{base}({num_file}).{ext}"

                # Scrivi file
                with open(current_filename, 'w', encoding='utf-8', newline='') as f:
                    fieldnames = ['Id / Barcode di Vendita', 'Data', 'Tipo', 'Quantità', 'Costo', 'Note']
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(chunk)

                print(f"OK - Creato: {current_filename} ({len(chunk)} righe)")
                num_file += 1

    def _scrivi_html_errori(self, errori):
        """Genera un file HTML con report errori leggibile"""
        from datetime import datetime

        filename = "output/file_errori.html"

        # Usa data personalizzata se fornita, altrimenti usa data corrente
        if self.custom_datetime:
            data_generazione = datetime.strptime(self.custom_datetime, '%Y-%m-%d %H:%M').strftime('%d/%m/%Y %H:%M:%S')
        else:
            data_generazione = datetime.now().strftime('%d/%m/%Y %H:%M:%S')

        # Raggruppa errori per tipo
        errori_per_tipo = {}
        for errore in errori:
            tipo = errore.get('tipo_errore', 'altro')
            if tipo not in errori_per_tipo:
                errori_per_tipo[tipo] = []
            errori_per_tipo[tipo].append(errore)

        html = f"""<!DOCTYPE html>
<html lang="it">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Report Errori - Inventario</title>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #d32f2f;
            border-bottom: 3px solid #d32f2f;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #1976d2;
            margin-top: 30px;
            padding: 10px;
            background-color: #e3f2fd;
            border-left: 4px solid #1976d2;
        }}
        .summary {{
            background-color: #fff3e0;
            border-left: 4px solid #ff9800;
            padding: 15px;
            margin: 20px 0;
        }}
        .summary h3 {{
            margin-top: 0;
            color: #e65100;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 20px 0;
        }}
        th {{
            background-color: #424242;
            color: white;
            padding: 12px;
            text-align: left;
            font-weight: bold;
        }}
        td {{
            padding: 10px;
            border-bottom: 1px solid #ddd;
        }}
        tr:hover {{
            background-color: #f5f5f5;
        }}
        .badge {{
            display: inline-block;
            padding: 4px 8px;
            border-radius: 4px;
            font-size: 12px;
            font-weight: bold;
        }}
        .badge-error {{
            background-color: #ffebee;
            color: #c62828;
        }}
        .badge-notfound {{
            background-color: #fff3e0;
            color: #e65100;
        }}
        .badge-negative {{
            background-color: #fce4ec;
            color: #880e4f;
        }}
        .footer {{
            margin-top: 30px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            text-align: center;
            color: #666;
            font-size: 14px;
        }}
        .stat {{
            display: inline-block;
            margin: 10px 20px;
            font-size: 18px;
        }}
        .stat-number {{
            font-size: 32px;
            font-weight: bold;
            color: #d32f2f;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Report Errori - Sistema Inventario</h1>
        <p><strong>Data generazione:</strong> {data_generazione}</p>

        <div class="summary">
            <h3>Riepilogo Errori</h3>
            <div class="stat">
                <div class="stat-number">{len(errori)}</div>
                <div>Errori Totali</div>
            </div>
"""

        # Aggiungi conteggi per tipo
        for tipo, lista in errori_per_tipo.items():
            tipo_label = {
                'movimento_mai_negativo': 'Movimenti Negativi',
                'giacenza_negativa': 'Giacenze Negative',
                'codice_non_trovato': 'Codici Non Trovati',
                'nessuna_lettura': 'Nessuna Lettura',
                'codice_non_movimentato': 'Codici Non Movimentati'
            }.get(tipo, tipo.replace('_', ' ').title())

            html += f"""
            <div class="stat">
                <div class="stat-number">{len(lista)}</div>
                <div>{tipo_label}</div>
            </div>
"""

        html += """
        </div>
"""

        # Sezione per ogni tipo di errore
        for tipo, lista in sorted(errori_per_tipo.items()):
            tipo_label = {
                'movimento_mai_negativo': 'Movimenti Negativi (Scarico Non Consentito)',
                'giacenza_negativa': 'Giacenze Negative',
                'codice_non_trovato': 'Codici Non Trovati in Giacenze',
                'nessuna_lettura': 'Codici in Giacenze Senza Letture',
                'codice_non_movimentato': 'Codici Non Movimentati (Giacenza Zero)'
            }.get(tipo, tipo.replace('_', ' ').title())

            badge_class = {
                'movimento_mai_negativo': 'badge-negative',
                'giacenza_negativa': 'badge-error',
                'codice_non_trovato': 'badge-notfound',
                'nessuna_lettura': 'badge-notfound',
                'codice_non_movimentato': 'badge-notfound'
            }.get(tipo, 'badge-error')

            html += f"""
        <h2>{tipo_label} <span class="badge {badge_class}">{len(lista)} errori</span></h2>
        <table>
            <thead>
                <tr>
                    <th>Codice Barre</th>
                    <th>Descrizione</th>
                    <th>Letture</th>
                    <th>Giacenza</th>
                    <th>Movimento</th>
                </tr>
            </thead>
            <tbody>
"""

            for errore in lista:
                html += f"""
                <tr>
                    <td><strong>{errore['codice']}</strong></td>
                    <td>{errore['descrizione']}</td>
                    <td>{errore['Letture']}</td>
                    <td>{errore['giacenza']}</td>
                    <td>{errore['movimento']}</td>
                </tr>
"""

            html += """
            </tbody>
        </table>
"""

        html += f"""
        <div class="footer">
            <p>Sistema di Controllo Movimenti Inventario - Generato automaticamente</p>
            <p>File CSV disponibile: <strong>file_errori.csv</strong></p>
        </div>
    </div>
</body>
</html>
"""

        with open(filename, 'w', encoding='utf-8') as f:
            f.write(html)

    def _scrivi_csv_eliminate(self, righe):
        """Scrive un file CSV con le righe eliminate (movimento = 0) per test"""
        filename = "output/eliminate_test.csv"

        if not righe:
            with open(filename, 'w', encoding='utf-8', newline='') as f:
                fieldnames = ['codice', 'Letture', 'giacenza', 'movimento', 'risultato', 'descrizione']
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
            return

        with open(filename, 'w', encoding='utf-8', newline='') as f:
            fieldnames = ['codice', 'Letture', 'giacenza', 'movimento', 'risultato', 'descrizione']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(righe)

    def stampa_statistiche(self, num_codici_unici):
        """Stampa statistiche finali"""
        print("\n" + "="*60)
        print("STATISTICHE FINALI")
        print("="*60)
        print(f"Totale letture elaborate:     {self.stats['totale_letture']}")
        print(f"Movimenti validi:             {self.stats['movimenti_validi']}")
        print(f"  (include carichi e scarichi)")
        print(f"Errori rilevati:              {self.stats['errori_totali']}")
        print(f"  - Giacenze negative:        {self.stats['giacenze_negative']}")
        print(f"  - Codici non trovati:       {self.stats['codici_non_trovati']}")
        print(f"  - Nessuna lettura:          {self.stats['nessuna_lettura']}")
        print(f"  - Codici non movimentati:   {self.stats['codici_non_movimentati']}")
        print(f"Righe eliminate (mov=0):      {self.stats['righe_eliminate']}")
        print("="*60)

        # Verifica bilancio
        totale_output = (self.stats['movimenti_validi'] +
                        self.stats['errori_totali'] +
                        self.stats['righe_eliminate'])

        print(f"\nVerifica bilancio: input={num_codici_unici} vs output={totale_output}")
    
    def esegui(self):
        """Esegue l'intero processo"""
        print("\n" + "="*60)
        print("GENERATORE MOVIMENTI INVENTARIO")
        print("="*60 + "\n")

        # Step 1: Leggi giacenze
        giacenze_dict = self.leggi_giacenze()

        # Step 2: Leggi e conta letture
        conteggi = self.leggi_letture()

        # Step 3: Genera output
        self.genera_csv_output(conteggi, giacenze_dict)

        # Step 4: Stampa statistiche
        self.stampa_statistiche(len(conteggi))

        print("\nOK - Elaborazione completata con successo!\n")


def richiedi_data_ora():
    """
    Richiede opzionalmente data e ora all'utente
    Returns: stringa nel formato 'YYYY-MM-DD HH:MM' o None
    """
    from datetime import datetime

    print("\n" + "="*60)
    print("INSERIMENTO DATA/ORA (OPZIONALE)")
    print("="*60)
    print("Premi INVIO per usare data/ora corrente")
    print("Oppure inserisci una data/ora personalizzata:")
    print()

    # Richiedi data
    data_input = input("Data (formato GG/MM/AA): ").strip()

    if not data_input:
        # Nessun input - usa data/ora corrente
        print("Utilizzo data/ora corrente")
        return None

    # Valida formato data
    try:
        # Converte GG/MM/AA in oggetto datetime
        giorno, mese, anno = data_input.split('/')

        # Gestisci anno a 2 cifre (es: 26 -> 2026)
        anno = int(anno)
        if anno < 100:
            anno += 2000

        giorno = int(giorno)
        mese = int(mese)

        # Verifica validità della data
        data_obj = datetime(anno, mese, giorno)

    except (ValueError, IndexError):
        print(f"ERRORE: Formato data non valido. Utilizzo data corrente.")
        return None

    # Richiedi ora (opzionale)
    ora_input = input("Ora (formato HH:MM, opzionale): ").strip()

    if ora_input:
        # Valida formato ora
        try:
            ore, minuti = ora_input.split(':')
            ore = int(ore)
            minuti = int(minuti)

            if ore < 0 or ore > 23 or minuti < 0 or minuti > 59:
                raise ValueError("Ora o minuti fuori range")

            # Costruisci datetime completo
            data_obj = datetime(anno, mese, giorno, ore, minuti)

        except (ValueError, IndexError):
            print(f"ERRORE: Formato ora non valido. Utilizzo 00:00.")
            data_obj = datetime(anno, mese, giorno, 0, 0)
    else:
        # Nessuna ora specificata - usa 00:00
        data_obj = datetime(anno, mese, giorno, 0, 0)

    # Ritorna nel formato richiesto dal sistema
    datetime_str = data_obj.strftime('%Y-%m-%d %H:%M')
    print(f"Data/ora impostata: {data_obj.strftime('%d/%m/%Y %H:%M')}")

    return datetime_str


def main():
    """Funzione principale"""

    # Configurazione file
    GIACENZE_FILE = "input/Giacenze.xlsx"
    LETTURE_FILE = "input/letture.xlsx"
    OUTPUT_MOVEMENTS = "output/movements.csv"
    OUTPUT_ERRORS = "output/file_errori.csv"

    # Crea cartella output se non esiste
    os.makedirs("output", exist_ok=True)

    # Verifica esistenza file
    if not os.path.exists(GIACENZE_FILE):
        print(f"ERRORE: File {GIACENZE_FILE} non trovato nella directory corrente")
        print(f"   Directory corrente: {os.getcwd()}")
        sys.exit(1)

    if not os.path.exists(LETTURE_FILE):
        print(f"ERRORE: File {LETTURE_FILE} non trovato nella directory corrente")
        print(f"   Directory corrente: {os.getcwd()}")
        sys.exit(1)

    # Richiedi data/ora personalizzata (opzionale)
    custom_datetime = richiedi_data_ora()

    # Crea generatore ed esegui
    generator = InventoryMovementGenerator(
        GIACENZE_FILE,
        LETTURE_FILE,
        OUTPUT_MOVEMENTS,
        OUTPUT_ERRORS,
        custom_datetime
    )

    generator.esegui()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nOperazione interrotta dall'utente")
        sys.exit(0)
    except Exception as e:
        print(f"\nERRORE CRITICO: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
