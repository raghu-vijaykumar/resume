# Résumés

For Raghu Vijaykumar, `resume.md` is the editable source. `raghu_vijaykumar.pdf` is the generated résumé. The layout is a single-column, selectable-text PDF with clickable profile and project links.

## Update and build

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build_resume.py
```

Edit the Markdown in place and rebuild. Review the rendered PDF after changes, especially page breaks, long bullets, and dates. The renderer supports headings, bullets, bold text, links, a `---` divider between the contact block and summary, and ` | ` separators for aligned company/role dates.

For Rakshitha YR, edit `rakshithayr.md` and rebuild with both arguments to keep the two outputs separate.

```sh
python build_resume.py --source rakshithayr.md --output rakshithayr.pdf
```

The first level-one heading supplies the PDF author and footer name. Place `<!-- pagebreak -->` between employers to start the next employer on a new page.

Use `<!-- compact -->` on its own line for smaller margins and tighter typography without running headers or footers. Check the page count after editing.
