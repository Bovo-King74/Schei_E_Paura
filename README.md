# Investo: tracker di portafoglio con notifiche Telegram

Un sito statico, gratuito e senza server, per tenere traccia di azioni ed ETF, vedere rendimenti e andamento, e ricevere notifiche su Telegram. Gira interamente su **GitHub Pages** e **GitHub Actions**.

> **Avviso:** questo progetto è uno strumento di tracciamento a scopo informativo. Non fornisce consulenza finanziaria, non esegue ordini e non è affiliato a nessun broker. Investire comporta il rischio di perdere capitale. Le decisioni sono tue.

## Cosa fa

- Dashboard con valore del portafoglio, capitale investito, guadagno in € e %, grafico dell'andamento.
- Composizione per titolo, tabella delle posizioni (prezzo medio, prezzo attuale, guadagno, variazione giornaliera).
- Barra di avanzamento del fondo di emergenza.
- Sezione "Analisi": miglior e peggior posizione, distanza dal massimo del portafoglio, avviso di concentrazione.
- Watchlist e storico delle ultime notifiche.
- Notifiche Telegram:
  - alert se un titolo si muove oltre una soglia giornaliera;
  - report settimanale (venerdì);
  - promemoria mensile per il fondo di emergenza.
- Tema chiaro/scuro automatico, adatto al telefono.

## Come funziona

```
portfolio.json  ->  update.py (GitHub Actions, giorni feriali)  ->  data.json  ->  index.html (GitHub Pages)
                          |
                          +--> Telegram (alert e report)
```

1. Tu registri gli acquisti in `portfolio.json` (nessuna API del broker necessaria).
2. Ogni giorno feriale il workflow esegue `update.py`, che scarica i prezzi, calcola i risultati e aggiorna `data.json`.
3. Il sito legge `data.json` e mostra i dati. Le notifiche partono da Telegram.

## Installazione (circa 15 minuti)

### 1. Copia il progetto
Fai un fork o usa "Use this template", poi tieni il repository **privato** se inserisci i tuoi dati reali (vedi la sezione Privacy).

### 2. Crea il bot Telegram
1. Su Telegram scrivi a **@BotFather** e invia `/newbot`. Scegli nome e username (deve finire con `bot`).
2. Copia il **token** che ricevi.
3. Scrivi un messaggio qualsiasi al tuo bot.
4. Apri nel browser `https://api.telegram.org/botIL_TUO_TOKEN/getUpdates` e copia il numero dopo `"chat":{"id":`. È il tuo **chat ID**.

### 3. Aggiungi i Secrets
Nel repository: *Settings → Secrets and variables → Actions → New repository secret*.

| Nome | Valore |
|---|---|
| `TELEGRAM_TOKEN` | il token di BotFather |
| `TELEGRAM_CHAT_ID` | il tuo chat ID |

Non scrivere mai token o chiavi nei file del repository.

### 4. Attiva il sito
*Settings → Pages →* branch `main`, cartella `/ (root)`.

### 5. Primo avvio
*Actions → update → Run workflow*. Dopo circa un minuto `data.json` si aggiorna e il sito mostra i dati.

## Configurazione

Modifica `portfolio.json`:

```json
{
  "alert_pct": 4,
  "fund": {"target": 3000, "current": 0},
  "watchlist": ["VWCE.DE", "IWDA.AS"],
  "transactions": [
    {"date": "2026-01-15", "symbol": "VWCE.DE", "qty": 0.5, "price": 135.2, "fee": 0}
  ]
}
```

- `alert_pct`: soglia (in %) della variazione giornaliera che fa partire un alert.
- `fund`: obiettivo e importo attuale del fondo di emergenza.
- `watchlist`: titoli da osservare senza possederli.
- `transactions`: acquisti. `symbol` è il simbolo di Yahoo Finance (es. `VWCE.DE` per Xetra, `IWDA.AS` per Amsterdam, `ENI.MI` per Milano).

Dopo ogni acquisto sul tuo broker aggiungi una riga. Per testare le notifiche, imposta temporaneamente `alert_pct` a `0` e rilancia il workflow.

## Limiti noti

- **Fonte dati:** i prezzi arrivano da Yahoo Finance tramite un endpoint non ufficiale. Può cambiare o bloccarsi senza preavviso e i dati possono avere ritardi.
- **Vendite:** nella versione attuale sono gestite in modo approssimativo e non viene calcolata la plusvalenza fiscale.
- **Valuta:** si assume che i prezzi siano in euro. Per titoli in altre valute servono conversioni non ancora implementate.
- **Tasse:** il progetto non è uno strumento fiscale. Verifica gli obblighi dichiarativi con un professionista.

## Privacy

Il sito mostra i tuoi importi a chiunque abbia il link. Se pubblichi il repository:
- usa dati di esempio in `portfolio.json` e `data.json`;
- tieni i dati personali in una copia privata (o in un fork privato);
- non pubblicare mai screenshot con token o chat ID.

## Idee per il futuro

- Notizie sui titoli (es. Finnhub, con chiave API facoltativa).
- Gestione delle vendite e calcolo delle plusvalenze.
- Import automatico dell'estratto conto CSV del broker.
- Regole di ribilanciamento e simulazione del PAC.
- Supporto a più valute.

## Contribuire

Segnalazioni e pull request sono benvenute. Prima di aprire una PR, verifica che `python3 update.py` giri senza errori con i dati di esempio.

## Licenza

Rilasciato sotto licenza **MIT**. Aggiungi un file `LICENSE` con il testo della licenza e il tuo nome.
