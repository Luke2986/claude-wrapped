# Claude Wrapped

A skill for Claude that builds the Wrapped of your year with Claude: Claude Code, the desktop app, Cowork and your claude.ai chats, as vertical cards (PNG and PDF) ready to share.

Una skill per Claude che costruisce il Wrapped del tuo anno con Claude: Claude Code, app desktop, Cowork e le chat di claude.ai, in card verticali (PNG e PDF) pronte da condividere.

## English

### What it does

It does not just run on whatever it finds. It works with you in seven steps:

1. asks language, period and whether you will share the cards;
2. checks which Claude data exists on your computer;
3. tells you what is missing and guides you to get it (for example the claude.ai data export);
4. asks which names can appear and which topics to leave out;
5. computes your numbers and finds your own themes from session and chat titles;
6. plans the cards with you, including a profile built on your data;
7. designs the cards, checks the layout automatically, exports PNG and PDF.

Themes, rankings and profile come from your data. There are no preset categories.

### Privacy

- Everything runs on your computer. Nothing is uploaded.
- The scripts use dates, counts, titles and tool names. They never write the text of your messages.
- Titles stay in a local `data/` folder. You approve every name before it goes on a card.

### Requirements

- Claude Code, or the Claude desktop app (Code tab or Cowork), with access to your files.
- Python 3.8 or later (standard library only).
- Chrome, Edge, Brave or Chromium to export images. Without one you get an HTML file to print.

### Install

Copy the folder `skills/claude-wrapped` into your skills folder:

```bash
git clone https://github.com/Luke2986/claude-wrapped.git
```

```bash
cp -r claude-wrapped/skills/claude-wrapped ~/.claude/skills/
```

Then open Claude Code or the desktop app and write: "Make my Claude Wrapped".

### Change it

MIT licence. Take it, adapt it to other tools, change the cards. Keep the licence file with the copyright notice in every copy, and if you publish your own version please link back to this repository.

## Italiano

### Cosa fa

Non parte dritta con quello che trova. Lavora con te in sette passi:

1. chiede lingua, periodo e se condividerai le card;
2. guarda quali dati di Claude ci sono sul tuo computer;
3. ti dice cosa manca e ti guida a procurartelo (per esempio l'export dei dati di claude.ai);
4. chiede quali nomi possono comparire e quali argomenti lasciare fuori;
5. calcola i tuoi numeri e trova i tuoi temi dai titoli di sessioni e chat;
6. pianifica le card con te, compreso un profilo costruito sui tuoi dati;
7. disegna le card, controlla l'impaginazione in automatico, esporta PNG e PDF.

Temi, classifiche e profilo escono dai tuoi dati. Non ci sono categorie già pronte.

### Privacy

- Tutto gira sul tuo computer. Non viene caricato niente.
- Gli script usano date, conteggi, titoli e nomi degli strumenti. Non scrivono mai il testo dei tuoi messaggi.
- I titoli restano in una cartella locale `data/`. Ogni nome lo approvi tu prima che finisca su una card.

### Cosa serve

- Claude Code, oppure l'app desktop di Claude (scheda Code o Cowork), con accesso ai tuoi file.
- Python 3.8 o successivo (solo libreria standard).
- Chrome, Edge, Brave o Chromium per esportare le immagini. Senza, ottieni un file HTML da stampare.

### Installazione

Copia la cartella `skills/claude-wrapped` nella tua cartella delle skill (comandi qui sopra). Poi apri Claude Code o l'app desktop e scrivi: "Fammi il mio Wrapped di Claude".

### Modificala

Licenza MIT. Prendila, adattala ad altri strumenti, cambia le card. Tieni in ogni copia il file della licenza con la nota di copyright, e se pubblichi una tua versione metti un link a questo repository.
