#!/bin/bash

# my-claude-skills setup script
# Creates symlinks from this repo to ~/.claude/

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CLAUDE_DIR="$HOME/.claude"

echo "Setting up Claude Code skills and commands..."

# Create ~/.claude if it doesn't exist
mkdir -p "$CLAUDE_DIR"

# Backup existing directories if they're not symlinks
for dir in commands skills subagents; do
    target="$CLAUDE_DIR/$dir"
    if [ -e "$target" ] && [ ! -L "$target" ]; then
        backup="$target.backup.$(date +%Y%m%d%H%M%S)"
        echo "Backing up existing $dir to $backup"
        mv "$target" "$backup"
    fi
done

# Create symlinks
ln -sfn "$SCRIPT_DIR/commands" "$CLAUDE_DIR/commands"
ln -sfn "$SCRIPT_DIR/skills" "$CLAUDE_DIR/skills"
ln -sfn "$SCRIPT_DIR/subagents" "$CLAUDE_DIR/subagents"

echo ""
echo "Done! Symlinks created:"
echo "  $CLAUDE_DIR/commands -> $SCRIPT_DIR/commands"
echo "  $CLAUDE_DIR/skills -> $SCRIPT_DIR/skills"
echo "  $CLAUDE_DIR/subagents -> $SCRIPT_DIR/subagents"
