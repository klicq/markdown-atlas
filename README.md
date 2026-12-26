# Markdown Atlas

Find broken links and orphaned notes in a Markdown folder with an optional DOT export.

Use this on a handbook or notes repository to find pages with no inbound links.

```sh
python atlas.py example
python atlas.py example --dot > notes.dot
dot -Tsvg notes.dot -o notes.svg
```

Only the last step requires Graphviz. The default JSON output includes links,
orphans and missing targets with source line numbers. A missing target sets exit status 1.
The example identifies Index.md as the entry point.

Supports ordinary inline links to .md files, fragments and percent-encoded paths.
Skips images, fenced examples, hidden folders and remote links. Reference links,
nested parentheses and fragment validation fall outside this parser.

## Tests

Run `python3 -m unittest -v` in the project directory with Python 3.11+.
