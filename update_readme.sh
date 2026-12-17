#!/bin/bash

# Base URL of your main repository (adjust with your username and repo name)
MAIN_REPO_URL="https://github.com/CEIT-SSC/acm-knowledge-sharing"
SUBMODULE_URL="https://github.com/aut-icpc/containerized-DOMjudge"

# Create a new README.md file
echo "# Markdown Files Index" > README.md
echo "" >> README.md
echo "This file contains links to all markdown files in this repository and its submodules." >> README.md
echo "" >> README.md

# Function to extract the first H1 header from a markdown file
extract_header() {
  local file=$1
  # Extract the first line starting with `# ` (H1 header) or fallback to the file name
  grep -m 1 '^# ' "$file" | sed 's/^# //' || basename "$file"
}

# Add markdown files from the main repository
echo "## Main Repository Files" >> README.md
find . -name "*.md" ! -path "./domjudge/containerized-DOMjudge/*" | while read -r file; do
  # Extract the H1 header or use the file name as fallback
  HEADER=$(extract_header "$file")
  # Remove ./ prefix for GitHub-compatible links
  RELATIVE_PATH=$(echo "$file" | sed 's|./||')
  echo "- [${HEADER}](${MAIN_REPO_URL}/blob/master/${RELATIVE_PATH})" >> README.md
done

# Add markdown files from the submodule
echo "" >> README.md
echo "## Submodule: containerized-DOMjudge" >> README.md
find domjudge/containerized-DOMjudge -name "*.md" | while read -r file; do
  # Extract the H1 header or use the file name as fallback
  HEADER=$(extract_header "$file")
  # Remove domjudge/containerized-DOMjudge/ prefix for GitHub-compatible links
  SUBMODULE_RELATIVE_PATH=$(echo "$file" | sed 's|domjudge/containerized-DOMjudge/||')
  echo "- [${HEADER}](${SUBMODULE_URL}/blob/master/${SUBMODULE_RELATIVE_PATH})" >> README.md
done

echo "" >> README.md
