#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Applicazione Web - Sistema di Controllo Movimenti Inventario
Interfaccia Streamlit per il confronto giacenze/letture
"""

import streamlit as st
import pandas as pd
import csv
from collections import Counter
from datetime import datetime
import io
import zipfile

# Import della classe originale
from inventory_movement_generator import InventoryMovementGenerator


class WebInventoryApp:
    """Wrapper per l'applicazione web"""
    
    def __init__(self):
        self.giacenze_dict = None
        self.conteggi = None
        self.generator = None
        
    def elabora_file(self, giacenze_file, letture_file, custom_datetime=None):
        """Elabora i file caricati e restituisce i risultati"""
        
        # Crea file temporanei in memoria
        giacenze_path = "temp_giacenze.xlsx"
        letture_path = "temp_letture.xlsx"
        
        # Salva i file caricati
        with open(giacenze_path, "wb") as f:
            f.write(giacenze_file.getvalue())
        with open(letture_path, "wb") as f:
            f.write(letture_file.getvalue())
        
        # Crea il generatore
        self.generator = InventoryMovementGenerator(
            giacenze_path,
            letture_path,
            "output/movements.csv",
            "output/file_errori.csv",
            custom_datetime
        )
        
        # Leggi i dati
        self.giacenze_dict = self.generator.leggi_giacenze()
        self.conteggi = self.generator.leggi_letture()
        
        # Genera i file di output (in memoria)
        movimenti_validi = []
        errori = []
        eliminate = []
        
        # Elabora ogni codice scansionato
        for codice, conteggio in sorted(self.conteggi.items()):
            is_valid, movimento, risultato, tipo_errore, descrizione = \
                self.generator.valida_movimento(codice, conteggio, self.giacenze_dict)
            
            giacenza = self.giacenze_dict[codice]['giacenza'] if codice in self.giacenze_dict else 0
            
            riga = {
                'codice': codice,
                'Letture': conteggio,
                'giacenza': giacenza,
                'movimento': movimento,
                'risultato': risultato,
                'descrizione': descrizione
            }
            
            if is_valid is True:
                movimenti_validi.append(riga)
            elif is_valid is False:
                riga['tipo_errore'] = tipo_errore
                errori.append(riga)
                self.generator.stats['errori_totali'] += 1
            else:
                eliminate.append(riga)
        
        # Aggiungi codici mancanti
        for codice, dati_giacenza in sorted(self.giacenze_dict.items()):
            if codice not in self.conteggi:
                giacenza = dati_giacenza['giacenza']
                
                if giacenza < 0:
                    tipo_errore = 'giacenza_negativa'
                    self.generator.stats['giacenze_negative'] += 1
                elif giacenza > 0:
                    tipo_errore = 'nessuna_lettura'
                    self.generator.stats['nessuna_lettura'] += 1
                else:
                    tipo_errore = 'codice_non_movimentato'
                    self.generator.stats['codici_non_movimentati'] += 1
                
                errori.append({
                    'codice': codice,
                    'Letture': 0,
                    'giacenza': giacenza,
                    'movimento': 0,
                    'risultato': 'ERRORE',
                    'descrizione': dati_giacenza['descrizione'],
                    'tipo_errore': tipo_errore
                })
                self.generator.stats['errori_totali'] += 1
        
        return movimenti_validi, errori, eliminate
    
    def genera_csv_movements(self, movimenti, custom_datetime=None):
        """Genera il CSV dei movimenti"""
        if not custom_datetime:
            custom_datetime = datetime.now().strftime('%Y-%m-%d %H:%M')
        
        output = io.StringIO()
        
        output.write("Id / Barcode di Vendita,Data,Tipo,Quantità,Costo,Note\n")
        
        for mov in movimenti:
            codice = mov['codice']
            quantita = abs(mov['movimento'])
            
            if mov['movimento'] > 0:
                quantita_str = str(quantita)
            else:
                quantita_str = f"-{quantita}"
            
            output.write(f"{codice},{custom_datetime},CORRECTION,{quantita_str},,warehouse correction\n")
        
        return output.getvalue()
    
    def genera_csv_errori(self, errori):
        """Genera il CSV degli errori"""
        output = io.StringIO()
        writer = csv.DictWriter(output, fieldnames=['codice', 'Letture', 'giacenza', 'movimento', 'risultato', 'descrizione', 'tipo_errore'])
        writer.writeheader()
        writer.writerows(errori)
        return output.getvalue()


def main():
    st.set_page_config(
        page_title="Sistema Controllo Inventario",
        page_icon="📦",
        layout="wide"
    )
    
    st.title("📦 Sistema di Controllo Movimenti Inventario")
    st.markdown("---")
    
    # Sidebar per informazioni
    with st.sidebar:
        st.header("ℹ️ Informazioni")
        st.markdown("""
        ### Come funziona:
        1. Carica il file **Giacenze.xlsx**
        2. Carica il file **letture.xlsx**
        3. (Opzionale) Imposta data/ora
        4. Clicca su **Elabora**
        5. Scarica i file generati
        
        ### File di output:
        - **movements.csv**: Movimenti validi
        - **file_errori.csv**: Errori rilevati
        """)
    
    # Sezione upload file
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📄 File Giacenze")
        giacenze_file = st.file_uploader(
            "Carica Giacenze.xlsx",
            type=['xlsx'],
            help="File Excel con colonne: A=ID, B=Codice Barre, C=Descrizione, F=Giacenza"
        )
    
    with col2:
        st.subheader("📄 File Letture")
        letture_file = st.file_uploader(
            "Carica letture.xlsx",
            type=['xlsx'],
            help="File Excel con colonna A=Codice a barre scansionato"
        )
    
    # Sezione data/ora
    st.markdown("---")
    st.subheader("🕐 Data e Ora (opzionale)")
    
    col3, col4 = st.columns(2)
    with col3:
        use_custom_date = st.checkbox("Usa data/ora personalizzata")
    
    custom_datetime = None
    if use_custom_date:
        with col4:
            data_custom = st.date_input("Data", datetime.now())
            ora_custom = st.time_input("Ora", datetime.now().time())
            custom_datetime = f"{data_custom.strftime('%Y-%m-%d')} {ora_custom.strftime('%H:%M')}"
            st.info(f"Data/ora impostata: {custom_datetime}")
    
    # Pulsante elaborazione
    st.markdown("---")
    
    if st.button("🚀 Elabora File", type="primary", use_container_width=True):
        if not giacenze_file or not letture_file:
            st.error("⚠️ Carica entrambi i file prima di elaborare!")
        else:
            with st.spinner("⏳ Elaborazione in corso..."):
                try:
                    # Crea l'app e elabora
                    app = WebInventoryApp()
                    movimenti, errori, eliminate = app.elabora_file(
                        giacenze_file,
                        letture_file,
                        custom_datetime
                    )
                    
                    # Mostra statistiche
                    st.success("✅ Elaborazione completata!")
                    
                    st.markdown("### 📊 Statistiche")
                    col_stat1, col_stat2, col_stat3, col_stat4 = st.columns(4)
                    
                    with col_stat1:
                        st.metric("Totale Letture", app.generator.stats['totale_letture'])
                    with col_stat2:
                        st.metric("Movimenti Validi", len(movimenti))
                    with col_stat3:
                        st.metric("Errori Rilevati", len(errori))
                    with col_stat4:
                        st.metric("Righe Eliminate", len(eliminate))
                    
                    # Mostra dettagli errori
                    if errori:
                        st.markdown("#### 🔍 Dettaglio Errori")
                        errori_by_type = {}
                        for err in errori:
                            tipo = err.get('tipo_errore', 'altro')
                            errori_by_type[tipo] = errori_by_type.get(tipo, 0) + 1
                        
                        col_err1, col_err2, col_err3, col_err4 = st.columns(4)
                        with col_err1:
                            st.metric("Giacenze Negative", errori_by_type.get('giacenza_negativa', 0))
                        with col_err2:
                            st.metric("Codici Non Trovati", errori_by_type.get('codice_non_trovato', 0))
                        with col_err3:
                            st.metric("Nessuna Lettura", errori_by_type.get('nessuna_lettura', 0))
                        with col_err4:
                            st.metric("Non Movimentati", errori_by_type.get('codice_non_movimentato', 0))
                    
                    # Genera file per il download
                    st.markdown("---")
                    st.markdown("### 💾 Download File")
                    
                    col_dl1, col_dl2 = st.columns(2)
                    
                    with col_dl1:
                        if movimenti:
                            csv_movements = app.genera_csv_movements(movimenti, custom_datetime)
                            st.download_button(
                                label="📥 Scarica movements.csv",
                                data=csv_movements,
                                file_name="movements.csv",
                                mime="text/csv",
                                use_container_width=True
                            )
                        else:
                            st.info("Nessun movimento valido generato")
                    
                    with col_dl2:
                        if errori:
                            csv_errori = app.genera_csv_errori(errori)
                            st.download_button(
                                label="📥 Scarica file_errori.csv",
                                data=csv_errori,
                                file_name="file_errori.csv",
                                mime="text/csv",
                                use_container_width=True
                            )
                        else:
                            st.info("Nessun errore rilevato")
                    
                    # Anteprima dati
                    st.markdown("---")
                    st.markdown("### 👁️ Anteprima Dati")
                    
                    tab1, tab2 = st.tabs(["Movimenti Validi", "Errori"])
                    
                    with tab1:
                        if movimenti:
                            df_mov = pd.DataFrame(movimenti)
                            st.dataframe(df_mov, use_container_width=True)
                        else:
                            st.info("Nessun movimento da visualizzare")
                    
                    with tab2:
                        if errori:
                            df_err = pd.DataFrame(errori)
                            st.dataframe(df_err, use_container_width=True)
                        else:
                            st.info("Nessun errore da visualizzare")
                    
                except Exception as e:
                    st.error(f"❌ Errore durante l'elaborazione: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())


if __name__ == "__main__":
    main()
