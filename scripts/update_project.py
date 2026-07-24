import os
import json
import re
from pathlib import Path


# ============================================================
# CONFIGURATION
# ============================================================

PROJECTS_DIR = Path("projects")


# ============================================================
# GET DATA FROM GITHUB ACTIONS
# ============================================================

PROJECT_NAME = os.environ.get("PROJECT_NAME")

UPDATE_DATA_RAW = os.environ.get("UPDATE_DATA", "{}")


try:
    UPDATE_DATA = json.loads(UPDATE_DATA_RAW)

except json.JSONDecodeError as e:

    raise ValueError(
        f"Could not parse UPDATE_DATA: {e}"
    )


# ============================================================
# VALIDATE PROJECT NAME
# ============================================================

if not PROJECT_NAME:

    raise ValueError(
        "PROJECT_NAME is missing from GitHub Actions."
    )


print("=" * 60)

print("PROJECT UPDATE PROCESS STARTED")

print("=" * 60)

print(f"Project Name: {PROJECT_NAME}")

print(f"Update Data: {json.dumps(UPDATE_DATA, indent=2)}")


# ============================================================
# CREATE PROJECT FILE NAME
# ============================================================

def normalize_project_name(name):

    """
    Converts project names into a consistent
    Markdown filename format.

    Example:

    ACKO Insurance
    →
    acko-insurance.md

    Insight IQ
    →
    insight-iq.md
    """

    name = name.strip().lower()

    # Replace special characters
    name = re.sub(
        r"[^a-z0-9\s_-]",
        "",
        name
    )

    # Replace spaces and underscores with hyphens
    name = re.sub(
        r"[\s_]+",
        "-",
        name
    )

    # Remove duplicate hyphens
    name = re.sub(
        r"-+",
        "-",
        name
    )

    return name.strip("-")


# ============================================================
# FIND EXISTING PROJECT FILE
# ============================================================

def find_project_file(project_name):

    """
    Searches for an existing Markdown file
    matching the project name.
    """

    if not PROJECTS_DIR.exists():

        print(
            "Projects directory does not exist."
        )

        return None


    normalized_name = normalize_project_name(
        project_name
    )


    expected_filename = (
        normalized_name + ".md"
    )


    expected_path = (
        PROJECTS_DIR / expected_filename
    )


    print(
        f"Looking for: {expected_path}"
    )


    # Exact filename match
    if expected_path.exists():

        print(
            f"Existing project found: "
            f"{expected_path}"
        )

        return expected_path


    # Fallback search
    for file in PROJECTS_DIR.glob("*.md"):

        normalized_file_name = (
            normalize_project_name(
                file.stem
            )
        )


        if normalized_file_name == normalized_name:

            print(
                f"Existing project found: "
                f"{file}"
            )

            return file


    print(
        "Project file not found."
    )

    return None


# ============================================================
# CREATE NEW PROJECT MARKDOWN
# ============================================================

def create_new_project(
    project_name,
    data
):

    """
    Creates a new Markdown file
    for a new project.
    """


    filename = (
        normalize_project_name(
            project_name
        )
        + ".md"
    )


    file_path = (
        PROJECTS_DIR / filename
    )


    # Create projects directory
    PROJECTS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )


    content = f"""# {project_name}

## Basic Information

### Team Lead

{data.get("team_lead_name", "")}

### Client

{data.get("client_name", "")}

### Project Type

{data.get("project_type", "")}

### Project Status

{data.get("project_status", "")}


## Project Objective

{data.get("primary_objective", "")}


## Business Problem / Client Requirement

{data.get("business_problem", "")}


## Key Features

{data.get("new_features", "")}


## Key Highlights

{data.get("key_highlights", "")}


## Recent Updates

{data.get("recent_updates", "")}


## Technology Updates

{data.get("technology_updates", "")}


## Update History

- Initial project information added on {data.get("timestamp", "")}
"""


    file_path.write_text(
        content,
        encoding="utf-8"
    )


    print(
        f"Created new project file: "
        f"{file_path}"
    )


# ============================================================
# UPDATE EXISTING PROJECT
# ============================================================

def update_existing_project(
    file_path,
    data
):

    """
    Updates an existing Markdown file.

    This version updates the relevant sections
    instead of simply appending everything
    to the bottom.
    """


    existing_content = (
        file_path.read_text(
            encoding="utf-8"
        )
    )


    print(
        f"Reading existing file: "
        f"{file_path}"
    )


    # --------------------------------------------------------
    # Helper function to update a Markdown section
    # --------------------------------------------------------

    def update_section(
        content,
        section_name,
        new_value
    ):

        if not new_value:

            return content


        pattern = (
            rf"(## {re.escape(section_name)}\n)"
            rf"(.*?)(?=\n## |\Z)"
        )


        replacement = (
            rf"\1\n"
            f"{new_value.strip()}\n"
        )


        updated_content, count = re.subn(

            pattern,

            replacement,

            content,

            flags=re.DOTALL
        )


        # If section doesn't exist,
        # add it at the end

        if count == 0:

            updated_content = (
                content.rstrip()
                + f"\n\n## {section_name}\n\n"
                + new_value.strip()
                + "\n"
            )


        return updated_content


    # --------------------------------------------------------
    # Update Project Objective
    # --------------------------------------------------------

    existing_content = update_section(

        existing_content,

        "Project Objective",

        data.get(
            "primary_objective",
            ""
        )
    )


    # --------------------------------------------------------
    # Update Business Problem
    # --------------------------------------------------------

    existing_content = update_section(

        existing_content,

        "Business Problem / Client Requirement",

        data.get(
            "business_problem",
            ""
        )
    )


    # --------------------------------------------------------
    # Update Key Features
    # --------------------------------------------------------

    existing_content = update_section(

        existing_content,

        "Key Features",

        data.get(
            "new_features",
            ""
        )
    )


    # --------------------------------------------------------
    # Update Key Highlights
    # --------------------------------------------------------

    existing_content = update_section(

        existing_content,

        "Key Highlights",

        data.get(
            "key_highlights",
            ""
        )
    )


    # --------------------------------------------------------
    # Add Recent Update to Update History
    # --------------------------------------------------------

    recent_update = data.get(
        "recent_updates",
        ""
    )


    timestamp = data.get(
        "timestamp",
        ""
    )


    if recent_update:

        update_entry = (

            f"- **{timestamp}**: "
            f"{recent_update.strip()}"

        )


        # Find Update History section

        history_pattern = (

            r"(## Update History\n)"
            r"(.*?)(?=\n## |\Z)"

        )


        match = re.search(

            history_pattern,

            existing_content,

            flags=re.DOTALL

        )


        if match:

            history_content = (
                match.group(2).strip()
            )


            # Avoid duplicate updates

            if recent_update.strip() not in history_content:

                new_history = (

                    match.group(1)
                    + "\n"
                    + history_content
                    + "\n"
                    + update_entry
                    + "\n"

                )


                existing_content = (

                    existing_content[
                        :match.start()
                    ]

                    + new_history

                    + existing_content[
                        match.end():
                    ]

                )


        else:

            existing_content = (

                existing_content.rstrip()

                + "\n\n## Update History\n\n"

                + update_entry

                + "\n"

            )


    # --------------------------------------------------------
    # Update Technology Information
    # --------------------------------------------------------

    technology_update = data.get(
        "technology_updates",
        ""
    )


    if technology_update:

        existing_content = update_section(

            existing_content,

            "Technology Updates",

            technology_update

        )


    # --------------------------------------------------------
    # Save Updated Markdown
    # --------------------------------------------------------

    file_path.write_text(

        existing_content,

        encoding="utf-8"

    )


    print(

        f"Successfully updated: "
        f"{file_path}"

    )


# ============================================================
# MAIN
# ============================================================

def main():

    print(
        "\nSearching for project..."
    )


    project_file = find_project_file(

        PROJECT_NAME

    )


    if project_file:

        print(
            "\nExisting project detected."
        )


        update_existing_project(

            project_file,

            UPDATE_DATA

        )


    else:

        print(
            "\nNew project detected."
        )


        create_new_project(

            PROJECT_NAME,

            UPDATE_DATA

        )


    print(
        "\nProject update process completed."
    )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    main()
