# Testi della guida, italiano

Testi curati per domande e istruzioni. Adatta nomi e numeri alla situazione e tieni il tono: semplice, breve, una cosa alla volta. Dai del tu.

## Passo 1, avvio

> Costruisco il tuo Wrapped in sette passi: guardo quali dati hai, ti dico cosa manca e come procurartelo, ti faccio qualche domanda sulla privacy, trovo i tuoi temi, pianifico le card con te, poi le disegno e le esporto. Prima tre domande veloci.

1. Lingua delle card: italiano, inglese, altra.
2. Periodo: dal 1 gennaio a oggi, oppure altre date.
3. Le card le condividi (LinkedIn, social) o le tieni per te? Se le condividi sto più attento ai nomi.

## Passo 2, cosa ho trovato

> Ecco cosa ho trovato su questo computer per [periodo]:
>
> | Fonte | Trovata | Copre |
> |---|---|---|
> | Sessioni di Claude Code (dettaglio) | sì | giu - dic |
> | Sessioni di Claude Code (titoli) | sì | gen - dic |
> | Cowork | sì | set - dic |
> | Chat di claude.ai | non ancora | serve un export |

Poi una frase per ogni buco, e avvisa che li affronti uno alla volta.

## Passo 3, l'export di claude.ai

Prima chiedi:

> Usi Claude anche in chat (claude.ai dal browser, l'app desktop o l'app sul telefono)? Quelle conversazioni non stanno su questo computer: vanno richieste ad Anthropic. A te servono pochi minuti, poi si aspetta una mail.

Se sì, guida un'istruzione alla volta:

1. > Apri claude.ai (o l'app desktop), clicca sul tuo nome o sulle iniziali in basso a sinistra, poi **Impostazioni**.
2. > Vai su **Privacy** e clicca **Esporta dati**. Conferma. Dimmi quando hai fatto.
3. > Anthropic ti manda una mail con un link per scaricare. Può arrivare dopo pochi minuti o dopo qualche ora, e il link scade dopo circa un giorno. Dimmi quando arriva la mail.
4. > Scarica quello che il link ti dà e metti tutto in una sola cartella, per esempio `claude-export` dentro Download. Non decomprimere niente. Dimmi qual è la cartella.

I nomi dei menu cambiano tra una versione e l'altra. Se l'utente non trova una voce, chiedigli cosa vede sullo schermo invece di insistere.

Cosa può arrivare all'utente:

- **Un solo zip.** Contiene `conversations.json`. A posto.
- **Più zip** (conversations, projects, memories e altri). Qui servono solo `conversations` e `projects`. Vanno bene tutti nella stessa cartella.
- **Un file `manifest-….json` al posto dello zip.** È un elenco di link, uno per zip. Aprilo, mostra all'utente i link dei file conversations e projects e chiedigli di cliccarli e salvarli nella cartella. Non scaricare tu i file: i link sono personali e legati al suo account.

Poi rilancia l'inventario con `--export-dir` e conferma: "Vedo il tuo export: N chat."

Se l'utente preferisce non fare l'export:

> Nessun problema. Il Wrapped coprirà solo Claude Code e Cowork. Mancheranno le card sulle tue chat (quante, quando, su cosa).

## Passo 3, gli altri buchi

Mesi senza dettaglio:

> Per [mesi] ho l'elenco delle tue sessioni con i titoli, ma non il dettaglio di cosa è successo dentro: Claude Code cancella lo storico vecchio dopo un po'. Quindi i totali come sessioni e giorni attivi coprono tutto l'anno, mentre i conteggi di strumenti e comandi partono da [mese]. Ne tengo conto quando scelgo i numeri.

Nessun dato di Claude Code:

> Su questo computer non trovo lo storico di Claude Code. Lo usi su un altro computer o con un altro account? Se no, il Wrapped parlerà delle tue chat.

Nessun browser per l'export:

> Per trasformare le card in immagini uso Chrome o un altro browser della famiglia Chromium, e qui non ne trovo. Puoi installarne uno adesso, oppure alla fine ti do un file HTML da stampare in PDF dal tuo browser.

Consiglio per l'anno prossimo, solo se l'utente chiede perché manca lo storico: la durata si può alzare nelle impostazioni di Claude Code (`cleanupPeriodDays`). Dillo, non cambiarla tu.

## Passo 4, privacy

> Nei titoli di sessioni e chat ci sono spesso dei nomi: clienti, datori di lavoro, persone. Due domande.

1. Quali nomi possono comparire sulle card così come sono? (un tuo prodotto, un progetto open source). Tutto il resto lo descrivo in modo generico, per esempio "uno strumento di prenotazione per piccoli hotel".
2. Ci sono argomenti da lasciare fuori del tutto? I più comuni: salute, soldi e banca, famiglia, ricerca di lavoro.

> Lavoro solo su date, conteggi e titoli. Non leggo il testo delle tue conversazioni, e niente esce da questo computer.

## Passo 5, temi

> Dai tuoi titoli vedo questi temi. Il numero dice quante sessioni e chat toccano ciascuno; una sessione può contare in più temi.
>
> 1. [Tema], 214: [micro], [micro]
> 2. …
>
> Descriveresti così il tuo anno? Dimmi cosa unire, rinominare, togliere o aggiungere.

Sulle cose distinte:

> [N] chat su [argomento] non vuol dire [N] [cose]. Quanti [clienti / candidature / articoli] sono stati davvero? Va bene anche un numero tondo.

## Passo 6, piano

> Ecco il piano: [N] card. Per ciascuna il titolo e i numeri che ci metto. Dimmi cosa tagliare, aggiungere o cambiare prima che le disegni.

Profilo:

> Per il tuo profilo vedo tre possibilità, ciascuna sostenuta dai tuoi numeri: …

## Passo 7, design e chiusura

> Una domanda sull'aspetto: colori o atmosfera che ti piacerebbero, o qualcosa che non vuoi?

Chiusura:

> Fatto: [N] card. I PNG sono in [cartella], il PDF per il carosello di LinkedIn è [file].
> Nomi che compaiono sulle card: […]. Confermali uno per uno prima di condividere.
> Non è sulle card, te lo dico qui: [numeri che coprono un periodo più corto].
