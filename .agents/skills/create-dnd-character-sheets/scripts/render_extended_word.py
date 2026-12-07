"""Build and convert the Extended appendix through a Word-compatible renderer."""

import os
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

import pymupdf as pdf

from fill_base_sheet import section, spell_entries

TEMPLATE = (
    Path(__file__).resolve().parents[1]
    / "assets/templates/Appendix Template Extended.docx"
)


def _append_text(document, text, style="Normal"):
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.splitlines()
        if not any(line.strip() for line in lines):
            continue
        if all(re.match(r"^\s*[-*]\s+", line) for line in lines):
            for line in lines:
                document.add_paragraph(
                    re.sub(r"^\s*[-*]\s+", "", line), style="List Bullet"
                )
        else:
            document.add_paragraph("\n".join(lines), style=style)


def _append_markdown(document, text):
    for line in text.splitlines():
        heading = re.match(r"^(#{3,6})\s+(.+)$", line)
        if heading:
            document.add_heading(
                heading[2], level=min(len(heading[1]), 4)
            )
        elif re.match(r"^\s*[-*]\s+", line):
            document.add_paragraph(
                re.sub(r"^\s*[-*]\s+", "", line), style="List Bullet"
            )
        elif line.strip():
            document.add_paragraph(line, style="Normal")


def _citations(note):
    citations = dict.fromkeys(
        source for _, _, _, sources in spell_entries(note) for source in sources
    )
    for contents in (section(note, "Sources"), section(note, "Spell text attribution")):
        for line in contents.splitlines():
            citation = line.strip().removeprefix("- ")
            if citation:
                citations[citation] = None
    return list(citations)


def _build_document(data, note, destination):
    from docx import Document

    document = Document(TEMPLATE)
    for paragraph in document.paragraphs:
        paragraph._element.getparent().remove(paragraph._element)

    document.add_heading(f'CHARACTER ABILITIES: {data["name"]}', level=1)

    if data.get("feat"):
        document.add_heading("Feats", level=3)
        _append_text(document, str(data["feat"]))

    class_features = data.get("class_text")
    subclass_features = data.get("sub_text")
    if class_features or subclass_features:
        document.add_heading("Class Features", level=2)
        if class_features:
            _append_text(document, str(class_features))
        if subclass_features:
            document.add_heading("Subclass Features", level=3)
            _append_text(document, str(subclass_features))

    book = data.get("book")
    if book:
        document.add_heading("Spellbook and Preparation", level=3)
        _append_text(document, str(book))

    spells = list(spell_entries(note))
    if spells:
        document.add_heading("Spells", level=3)
        for name, level, contents, _ in spells:
            document.add_heading(name, level=4)
            level_label = "Cantrip" if level == 0 else str(level)
            _append_text(document, f"Spell Level: {level_label}")
            _append_text(document, contents)

    source_features = section(note, "Features")
    if source_features:
        _append_markdown(document, source_features)

    background = data.get("bg_text")
    if background:
        document.add_heading("Background Features", level=2)
        _append_text(document, str(background))

    species = data.get("species_text")
    if species:
        document.add_heading("Race", level=2)
        _append_text(document, str(species))

    story = section(note, "Full Backstory")
    if story and not story.casefold().startswith("no backstory"):
        document.add_heading("Full Backstory", level=3)
        _append_text(document, story)

    citations = _citations(note)
    if citations:
        document.add_heading("Sources", level=2)
        for citation in citations:
            _append_text(document, citation)

    document.core_properties.title = f'{data["name"]} Character Abilities'
    document.save(destination)


def _libreoffice():
    configured = os.environ.get("LIBREOFFICE_BIN")
    if configured:
        path = Path(configured)
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
        raise RuntimeError(f"LIBREOFFICE_BIN is not executable: {configured}")

    executable = shutil.which("soffice")
    if executable:
        return executable

    for path in (
        Path("/Applications/LibreOffice.app/Contents/MacOS/soffice"),
        Path("/Applications/LibreOffice.app/Contents/MacOS/soffice.bin"),
    ):
        if path.is_file() and os.access(path, os.X_OK):
            return str(path)
    raise RuntimeError(
        "LibreOffice is required for Extended PDF export; install it or set "
        "LIBREOFFICE_BIN to the soffice executable."
    )


def _convert_to_pdf(docx_path, output_directory, profile):
    command = [
        _libreoffice(),
        "--headless",
        f"-env:UserInstallation={profile.as_uri()}",
        "--convert-to",
        "pdf",
        "--outdir",
        str(output_directory),
        str(docx_path),
    ]
    try:
        result = subprocess.run(
            command, capture_output=True, text=True, timeout=120, check=False
        )
    except subprocess.TimeoutExpired as error:
        raise RuntimeError(
            f"LibreOffice did not finish converting {docx_path.name} to PDF."
        ) from error
    except OSError as error:
        raise RuntimeError(f"Could not run LibreOffice: {error}") from error
    if result.returncode:
        detail = (result.stderr or result.stdout).strip()
        raise RuntimeError(f"LibreOffice PDF conversion failed: {detail}")

    converted = output_directory / f"{docx_path.stem}.pdf"
    if not converted.is_file():
        detail = (result.stderr or result.stdout).strip()
        raise RuntimeError(
            f"LibreOffice completed without producing {converted.name}: {detail}"
        )
    return converted


def append_extended_word(base_pdf, destination, data, note, word_source=None):
    """Convert the complete Word appendix and append its PDF to the base sheet."""
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".extended-word-", dir=destination.parent) as tmp:
        workspace = Path(tmp)
        if word_source is None:
            docx_path = workspace / "Character Abilities.docx"
            _build_document(data, note, docx_path)
        else:
            docx_path = Path(word_source)
            if not docx_path.is_file():
                raise FileNotFoundError(f"Word appendix not found: {docx_path}")

        appendix_pdf = _convert_to_pdf(
            docx_path, workspace, workspace / "libreoffice-profile"
        )
        with pdf.open(base_pdf) as result, pdf.open(appendix_pdf) as appendix:
            if appendix.is_repaired or not appendix.page_count:
                raise ValueError("The Word appendix PDF is empty or repaired.")
            result.insert_pdf(appendix)
            result.save(destination, garbage=2, deflate=True)
