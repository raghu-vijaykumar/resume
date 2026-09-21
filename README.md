# Raghu Vijaykumar - Resume

`resume.md` is the editable source. `raghu_vijaykumar.pdf` is the generated résumé. The layout is a single-column, selectable-text PDF with clickable profile and project links.

## Update and build

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build_resume.py
```

Edit the Markdown in place and rebuild. Review the rendered PDF after changes, especially page breaks, long bullets, and dates. The renderer supports headings, bullets, bold text, links, a `---` divider between the contact block and summary, and ` | ` separators for aligned company/role dates.

The repository is initialized locally on `main`; no remote or commit is created. Private editing notes are ignored by Git and are not part of the résumé.
