# nlp-breathwork-coach

A Claude Code plugin for self-coaching with Neuro-Linguistic Programming (NLP) and breathwork. Claude coaches you to the standards of a certified NLP Practitioner. It sets well-formed outcomes, asks Meta Model questions, guides reframing, anchoring, the swish pattern, submodality shifts and perceptual positions, and pairs them with breathing protocols, all with safety screening. An optional Google Docs journal keeps a record of each session, so the coach can follow up on what you committed to last time.

## Commands

| Command | What it does |
|---|---|
| `/coach [topic]` | Full session: rate, regulate, outcome, technique, test, ecology check, future pace, next step |
| `/breathe [goal or protocol]` | Guided breathing: physiological sigh, extended exhale, coherent, box, 4-7-8, alternate nostril, awareness |
| `/reframe [belief]` | Work through a limiting belief with the Meta Model and reframing |
| `/anchor [state and situation]` | Install a resource anchor or circle of excellence for an upcoming moment |
| `/outcome [goal]` | Turn a goal or problem into a well-formed outcome and a first step |
| `/checkin` | A five-minute daily check-in |
| `/journal-setup [Drive link]` | Create or connect the Google Docs session journal |

If another plugin uses the same command name, use the full name, for example `/nlp-breathwork-coach:breathe`. You can also just talk: "I'm anxious about tomorrow's presentation" brings in the coaching skill on its own.

## Install

From GitHub, once this repo is pushed:

```
/plugin marketplace add <github-user>/nlp-breathwork-coach
/plugin install nlp-breathwork-coach@nlp-breathwork-coach
```

From a local clone:

```
/plugin marketplace add /path/to/nlp-breathwork-coach
/plugin install nlp-breathwork-coach@nlp-breathwork-coach
```

Restart Claude Code after installing.

## Session journal (optional)

The journal needs the Google Drive and Google Docs connectors. Run `/journal-setup` with a Drive folder link. It creates a doc called "NLP and Breathwork Coach: Session Journal" in that folder and saves its ID to `~/.config/nlp-breathwork-coach/config.json` on your machine. Nothing personal is stored in the plugin itself.

At the end of each session the coach shows you the entry it wants to add and waits for you to answer yes, edit or skip. Entries are appended at the end of the doc and never change your existing text.

## Personalise

- `skills/nlp-coach/references/persona.md` holds the coaching style that ships with the plugin. Edit its "Your preferences" section to change the default for everyone who installs your copy.
- `~/.config/nlp-breathwork-coach/persona.md` is for preferences only you should see, such as health details relevant to breathwork. It is read after the shared file and wins where they differ.

## Breath pacer

To follow a timed breathing pattern on screen, run the pacer in a separate terminal:

```
python3 skills/nlp-coach/scripts/pacer.py --list
python3 skills/nlp-coach/scripts/pacer.py coherent --minutes 3
```

## Safety and honesty

- This is self-coaching, not therapy or medical care. For trauma, persistent depression, addiction, eating disorders or any condition under treatment, the coach will point you to a licensed professional.
- If you mention thoughts of suicide or self-harm, the coach stops and gives crisis lines (Tele-MANAS 14416 in India, 988 in the US and Canada, Samaritans 116 123 in the UK and Ireland, or findahelpline.com elsewhere).
- Before breathwork the coach checks for pregnancy, heart, blood pressure, epilepsy and other conditions, and offers only gentle protocols with no breath holds where needed. Never practise breath holds in water or while driving.
- Claude follows the structure and ethics of NLP Practitioner training but holds no certificate. NLP has limited research support, so treat its techniques as structured reflection. Slow-breathing practices have stronger evidence for calming the body.

## Layout

```
.claude-plugin/       plugin.json, marketplace.json
commands/             one file per slash command
skills/nlp-coach/     SKILL.md (session flow and technique selection)
  references/         safety, NLP techniques, breathwork protocols, journal, persona
  scripts/            journal_entry.py (Docs index arithmetic), pacer.py (terminal breath pacer)
tests/                unit tests for journal_entry.py
docs/design.md        design notes
```

## Development

```
python3 -m unittest discover tests
claude plugin validate .
```

## License

MIT. See [LICENSE](LICENSE).
