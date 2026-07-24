import os
from pathlib import Path
import difflib


# ============================================================
# CONFIGURATION
# ============================================================

PROJECTS_DIR = Path("projects")


# ============================================================
# GET DATA FROM GITHUB ACTIONS
# ============================================================

DOCUMENT_NAME = os.environ.get(
    "DOCUMENT_NAME",
    ""
)


DOCUMENT_CONTENT = os.environ.get(
    "DOCUMENT_CONTENT",
    ""
)


DOCUMENT_ID = os.environ.get(
    "DOCUMENT_ID",
    ""
)


# ============================================================
# VALIDATION
# ============================================================

if not DOCUMENT_NAME:

    raise ValueError(
        "DOCUMENT_NAME is missing."
    )


if not DOCUMENT_CONTENT:

    raise ValueError(
        "DOCUMENT_CONTENT is missing."
    )


print("=" * 60)

print("GOOGLE DOC SYNC STARTED")

print("=" * 60)


print(
    f"Document Name: {DOCUMENT_NAME}"
)


print(
    f"Document ID: {DOCUMENT_ID}"
)


# ============================================================
# NORMALIZE FILE NAME
# ============================================================

def normalize_name(name):

    name = name.strip().lower()

    name = name.replace(
        ".docx",
        ""
    )

    name = name.replace(
        ".md",
        ""
    )

    name = name.replace(
        " ",
        "-"
    )

    return name


# ============================================================
# FIND MATCHING MARKDOWN FILE
# ============================================================

def find_markdown_file(
    document_name
):

    normalized_document_name = (
        normalize_name(
            document_name
        )
    )


    print(
        f"Looking for project: "
        f"{normalized_document_name}"
    )


    if not PROJECTS_DIR.exists():

        raise FileNotFoundError(

            f"Projects directory not found: "
            f"{PROJECTS_DIR}"

        )


    for file in PROJECTS_DIR.glob(
        "*.md"
    ):

        normalized_file_name = (
            normalize_name(
                file.stem
            )
        )


        if (
            normalized_file_name ==
            normalized_document_name
        ):

            print(
                f"Matching Markdown found: "
                f"{file}"
            )


            return file


    return None


# ============================================================
# SYNC DOCUMENT TO MARKDOWN
# ============================================================

def sync_document(
    markdown_file,
    document_content
):

    print(
        f"Reading Markdown: "
        f"{markdown_file}"
    )


    existing_content = (

        markdown_file
        .read_text(
            encoding="utf-8"
        )

    )


    # --------------------------------------------------------
    # Split both documents into lines
    # --------------------------------------------------------

    old_lines = (
        existing_content
        .splitlines()
    )


    new_lines = (
        document_content
        .splitlines()
    )


    # --------------------------------------------------------
    # Generate differences
    # --------------------------------------------------------

    diff = difflib.ndiff(

        old_lines,

        new_lines

    )


    added_lines = []

    removed_lines = []


    for line in diff:

        if line.startswith(
            "+ "
        ):

            added_lines.append(
                line[2:]
            )


        elif line.startswith(
            "- "
        ):

            removed_lines.append(
                line[2:]
            )


    print(
        "\nAdded lines:"
    )


    for line in added_lines:

        print(
            f"+ {line}"
        )


    print(
        "\nRemoved lines:"
    )


    for line in removed_lines:

        print(
            f"- {line}"
        )


    # --------------------------------------------------------
    # IMPORTANT
    #
    # The Google Doc is treated as the source of truth.
    #
    # Therefore the Markdown content becomes
    # exactly the same as the Google Doc content.
    # --------------------------------------------------------

    markdown_file.write_text(

        document_content,

        encoding="utf-8"

    )


    print(
        "\nMarkdown synchronized successfully."
    )


# ============================================================
# MAIN
# ============================================================

def main():

    markdown_file = (

        find_markdown_file(

            DOCUMENT_NAME

        )

    )


    if not markdown_file:

        raise FileNotFoundError(

            f"No matching Markdown file found "
            f"for document: {DOCUMENT_NAME}"

        )


    sync_document(

        markdown_file,

        DOCUMENT_CONTENT

    )


    print(
        "\nGoogle Doc sync completed."
    )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    main()
