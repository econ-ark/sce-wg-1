# Slides

Sources for the working group's slides. Each `.qmd` file here is one deck,
written in Quarto's reveal.js format and rendered to a single self-contained
HTML file in `docs/`, which the site publishes.

```sh
./build.sh meeting-2026-10-01-project-a
```

The build needs Quarto 1.10.18, the version that produced the first deck.

| File | Purpose |
| --- | --- |
| `_quarto.yml` | Presentation settings shared by every deck: slide size, transitions, the theme. |
| `wg-theme.scss` | Colours, type and slide components, matching the group site. |
| `wg-bar.html` | The script that draws the top bar and underlines the current part. |
| `fonts/` | IBM Plex Mono, Newsreader and Source Sans 3, embedded in each rendered deck. |
| `meeting-2026-10-01-project-a.qmd` | Project A slides for the first full-group meeting. |
| `meeting-slides-2026-10-01.md` | The Markdown draft of those slides, with speaker notes, kept as a record. |

## Where the format comes from

The first deck, `docs/meeting-2026-10-01.html`, was committed as rendered HTML
without its Quarto source. The theme, settings and top-bar script here were
recovered from that file on 1 October 2026. As a check, a source for the first
deck was written against them and rendered: its slide markup, compiled
stylesheet, embedded fonts and reveal.js settings were identical to the
original's. That reconstructed source is not kept here, so the first deck
cannot be rebuilt or overwritten from this directory; its source remains with
its author.

## Writing a deck

A deck's front matter gives the page title and lists the parts shown in the
top bar. A slide joins a part through `data-part`.

```markdown
---
pagetitle: "SCE Working Group 1: the title"
include-in-header:
  text: |
    <script>
      window.wgParts = [['first', 'First part'], ['second', 'Second part']];
    </script>
---

## [Label above the heading]{.eyebrow} The heading {#slide-id data-part="first"}
```

Slide components, each used in the Project A deck:

| Component | Markup | Use |
| --- | --- | --- |
| Title slide | `{.wg-title}`, with `.long` for a title that needs a smaller size | Opening slide: `.subtitle`, `.presenters`, `.foot`. |
| Text columns | `:::: {.mcols}` holding `::: {.col}`; add `.four` for four columns | Three or four short statements, each headed by a `.k` span. |
| Timeline | `:::: {.agenda}` holding `::: {.item}`; `.hl` highlights one item | A sequence with a label at the right of each item. |
| Two columns | `:::: {.split}` holding `.text` or `.wg-table` blocks | Text beside text, or text beside a table. |
| Table | `::: {.wg-table}` around a pipe table | Tabular material. |
| Hand-off slide | `{.handoff background-color="#1F476B"}` | A dark slide that names the next speaker. |
| Closing slide | `{.wg-close}`, with a `.thanks` span | Final slide with links. |

Speaker notes go in a `::: {.notes}` block at the end of each slide. The two
columns and the table were added after the first deck; the theme file marks
where the additions begin.
