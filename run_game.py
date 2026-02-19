import sys
import os

# Create a clean environment
current_dir = os.path.dirname(os.path.abspath(__file__))
src_path = os.path.join(current_dir, 'src')
if src_path not in sys.path:
    sys.path.insert(0, src_path)

from hpny_game.main import main

if __name__ == "__main__":
    main()
