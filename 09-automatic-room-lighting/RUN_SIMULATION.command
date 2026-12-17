#!/bin/zsh
# One-click software simulation launcher.
# Double-click this file: it runs the logic simulation in Terminal and opens
# the interactive simulation page in your default browser.

cd "$(dirname "$0")" || exit 1

echo "==================================================================="
echo " Automatic Room Lighting Controller - Software Simulation"
echo "==================================================================="
echo
python3 simulation.py | tee simulation_output.txt

echo
echo "Opening interactive simulation in your browser..."
open "interactive_simulation.html"
