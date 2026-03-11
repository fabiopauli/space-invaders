#!/bin/bash
# Space Invaders - Epic Edition Launcher
echo "🚀 Space Invaders Epic Edition"
echo "=============================="

# Check if pygame is installed
if ! python -c "import pygame" 2>/dev/null; then
    echo "Installing pygame..."
    python -m pip install pygame --quiet
fi

echo "Launching game..."
python -m space_invaders.main
echo "Thanks for playing! Share your score on X.com! 🔥"
