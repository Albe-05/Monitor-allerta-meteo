# Monitor allerta meteo

Sistema Python per il monitoraggio automatico di allegati PDF ricevuti via Gmail e l'invio di notifiche in caso di allerte meteo.

## Descrizione

Il progetto controlla periodicamente la casella Gmail, scarica allegati PDF con nome nel formato `#######.pdf`, analizza il contenuto per rilevare allerte nella zona `B3` e invia una email se viene rilevata un'allerta.

Sono avviati due thread:
- `main()`: verifica le email con allegati e analizza i PDF.
- `cleanFiles()`: elimina i file PDF più vecchi di un giorno dalla cartella corrente.

## Requisiti

- Python 3.11+ consigliato
- Librerie Python:
  - `pypdf==6.14.2`
  - `simplegmail==4.1.1`

## Installazione

1. Apri una shell nella cartella del progetto.
2. Installa le dipendenze:
   ```powershell
   pip install -r requirements.txt
   ```

## Configurazione Gmail

Il modulo `simplegmail` richiede l'accesso a Gmail tramite API Google e le credenziali appropriate.
Assicurati di configurare l'accesso OAuth per l'account Gmail che deve inviare e ricevere le email.

## Esecuzione

Esegui il file principale:

```powershell
python main.py
```

Il programma rimane in esecuzione e:
- controlla la posta ogni minuto
- rimuove i PDF più vecchi di un giorno ogni giorno

## Funzionalità principali

- scarica allegati `*.pdf` se hanno il nome che rispetta i requisiti per l'identificazione
- ricerca del testo in pagina per allerta meteo odierna e domani
- identifica codici di allerta:
  - `1` -> Arancione
  - `2` -> Rossa
- invia email con allegato al rilevamento dell'allerta

## Note

- La routine di pulizia elimina solo file PDF nella cartella corrente.
- Il controllo dei PDF fa affidamento su pagine specifiche del documento e su parole chiave come `allerta prevista per`, `oggi`, `domani`, `B3`.
