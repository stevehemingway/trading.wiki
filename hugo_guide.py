#!/usr/bin/env python3
"""
Guide: Convert trading.wiki to Hugo static site

This script provides step-by-step instructions for converting the normalized
markdown files in /home/steve/development/trading.wiki into a Hugo website.

The trading.wiki has been normalized with proper YAML front matter and tags
in the format: tags: [tag1, tag2, tag3]

This guide will help you:
1. Install Hugo
2. Create a new Hugo site
3. Move the markdown content
4. Configure Hugo to read from the wiki
5. Set up a basic theme and build the site
"""

import os
from pathlib import Path


def print_header(text):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_step(step_num, text):
    """Print a step number and description."""
    print(f"\n{step_num}. {text}")


def main():
    print_header("TRADING.WIKI TO HUGO WEBSITE CONVERSION GUIDE")
    print("\nThis guide will help you convert your normalized trading.wiki")
    print("into a Hugo static website.\n")

    print_step(1, "STEP 1: Install Hugo")

    print("""
    Hugo is not currently installed on this system. You have several options:

    Option A: Install via package manager (recommended)
    ------------------------------
    # On Fedora:
    sudo dnf install hugo

    # On Ubuntu/Debian:
    sudo apt-get install hugo

    # Or using your package manager of choice

    Option B: Install via snap
    -----------------------
    sudo snap install hugo --classic

    Option C: Install from binary
    ---------------------------
    # Download the latest Hugo binary for Linux:
    wget https://github.com/gohugoio/hugo/releases/download/v0.120.4/hugo_0.120.4_linux-amd64.tar.gz
    tar -xzf hugo_0.120.4_linux-amd64.tar.gz
    sudo mv hugo /usr/local/bin/

    Verify installation:
    hugo version
    """)

    print_step(2, "STEP 2: Create a New Hugo Site")

    print("""
    Create a new Hugo site in a directory of your choice:
    ------------------------------
    hugo new site trading-website
    cd trading-website

    This creates the basic Hugo directory structure:
    .
    ├── archetypes
    ├── config.toml
    ├── content
    ├── data
    ├── layouts
    └── static
    """)

    print_step(3, "STEP 3: Organize Content Structure")

    print("""
    The trading.wiki has markdown files organized in several ways:

    1. Root-level .md files (1496 files) - these are your main notes
    2. short/ subdirectory - short ideas with single-character subfolders
    3. long/ subdirectory - long-form analysis
    4. .agents/ and .playbooks/ - excluded from normalization

    Hugo recommends organizing content by path or by taxonomies (tags/categories).

    Recommended Hugo content structure:
    ------------------------------
    content/
    ├── posts/
    │   ├── 0669-HK.md
    │   ├── AVGO.md
    │   └── ...
    ├── research/
    │   └── ...
    └── tags/
        └── ...

    OR, use Hugo's content organization by path:
    content/
    ├── 0669-HK.md
    ├── AVGO.md
    └── ...
    """)

    print_step(4, "STEP 4: Move Markdown Content to Hugo")

    print("""
    You have two options for moving your content:

    Option A: Move all normalized .md files
    ------------------------------
    # Copy the normalized files to content/
    cp /home/steve/development/trading.wiki/*.md content/

    # Or organize into subdirectories:
    mkdir -p content/short content/long
    cp /home/steve/development/trading.wiki/short/*.md content/short/
    cp /home/steve/development/trading.wiki/long/*.md content/long/

    Option B: Selective import
    ------------------------------
    # Only import specific files or categories
    # Edit config.toml to control which files are processed
    """)

    print_step(5, "STEP 5: Configure Hugo Configuration")

    print("""
    Create or edit config.toml to suit your needs:
    ------------------------------
    # Basic config.toml
    baseURL = "https://yourdomain.com/"
    languageCode = "en-us"
    title = "Steve's Trading Wiki"
    theme = "ananke"  # or choose another theme

    # Enable tags and categories
    [taxonomies]
      tag = "tag"
      category = "category"

    # Optional: exclude certain files or directories
    [markup]
      [markup.goldmark]
        [markup.goldmark.tables]
          enable = true

    # Optional: pretty URLs (remove .html extension)
    [permalinks]
      posts = "/:title/"

    # Optional: table of contents
    [markup]
      [markup.goldmark.mtoc]
        enable = true
    """)

    print_step(6, "STEP 6: Choose a Hugo Theme")

    print("""
    Select a theme for your website:
    ------------------------------
    # Popular Hugo themes:
    # - ananke (default, clean)
    # - loveit (feature-rich)
    # - even (minimalist)
    # - hello-friend (simple)
    # - hugo-terminal (terminal-style)

    # To install a theme:
    git submodule add https://github.com/theminimalist/hugo-theme-ankanke themes/ankake
    # Or add to config.toml:
    # theme = "ankake"

    # Or create a custom theme tailored to your needs
    """)

    print_step(7, "STEP 7: Build the Site")

    print("""
    Once your content and configuration are set up, build the site:
    ------------------------------
    hugo

    This will:
    - Read all markdown files from content/
    - Process front matter and tags
    - Generate HTML pages
    - Output to public/ directory

    To start a development server with live reloading:
    hugo server

    Visit http://localhost:1313 to see your site in progress.
    """)

    print_step(8, "STEP 8: Customize and Extend")

    print("""
    Your trading.wiki content has been normalized with front matter like:
    ---
    tags: ["potential/short", "analyst/jehosaphat-research"]
    ---

    Hugo will automatically:
    - Parse the YAML front matter
    - Create tag pages based on the tags field
    - Generate a table of contents if enabled
    - Render markdown to HTML

    Additional customizations you might want:
    - Custom layouts for different content types
    - Syntax highlighting for code blocks
    - Image processing for any embedded images
    - Navigation menu configuration
    - Social media links
    - Search functionality (via Algolia or other services)
    """)

    print_header("CONVERSION SUMMARY")
    print("""
    Your trading.wiki has 1496 normalized markdown files ready for Hugo.
    
    Key features of the normalized content:
    - All files have proper YAML front matter with --- delimiters
    - Tags are in Jekyll/Hugo-compatible list format: tags: [tag1, tag2, ...]
    - Tags with special characters (/, spaces) are properly quoted
    - Files without front matter now have tags: [] added
    - Non-breaking spaces (U+00A0) converted to regular spaces
    
    Next steps:
    1. Install Hugo
    2. Create a new Hugo site
    3. Move your .md files to the content/ directory
    4. Configure config.toml
    5. Choose and set up a theme
    6. Run 'hugo' to build the site
    7. Preview with 'hugo server'
    """)


if __name__ == '__main__':
    main()