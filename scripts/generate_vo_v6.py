"""v6 narrator (client updates, 23 Nov): the v4.0 script with the client's line changes, in the option B voice (Clyde, deep,
epic, urgent). Several takes per group; scripts/pick_vo_v5.py --deep public/audio/v6/vo keeps the best take of each line.

  python3 scripts/generate_vo_v6.py 4
"""
import os, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generate_vo_v5 as G

EPIC = '[epic movie trailer narrator, very deep booming voice, intense, rising urgency]'
TAKES = {
    'A': ('[very deep booming voice, ominous, low, intense]', [('v01', 'A boat is running dark for the coast.')]),
    'B': ('[very deep, low and resonant, intense, controlled]', [('v02', 'Marlin is already out there.'), ('v03', 'Waiting.'), ('v04', 'Always ready.')]),
    'C': ('[very deep, urgent, commanding]', [('v05', 'It receives the mission.')]),  # was: It detects the contact.
    'D': (EPIC, [('v06', 'The nearest Marlins vector in.'), ('v07', 'Fifty miles in thirty minutes.')]),
    'E': ('[very deep, forceful, intense, every word hits hard]', [('v08', 'They close on the contact.')]),  # was: They isolate the contact.
    'F': ('[very deep, powerful, resolute, building]', [('v09', 'And they stay on it.'), ('v10', 'Until authorization arrives.')]),  # was: Until partners arrive.
    'G': ('[epic movie trailer narrator, very deep booming voice, each word a hammer blow]', [('v11', 'Sprint.'), ('v12', 'Shadow.'), ('v13', 'Stop.')]),
    'H': ('[very deep, epic, final]', [('v14', 'Marlin.')]),
}

if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    G.VOICE = '2EiwWnXFnvU5JabPnv8n'  # Clyde (option B)
    G.TAKES = TAKES
    G.OUT = pathlib.Path(__file__).resolve().parent.parent / 'public/audio/v6/vo'
    with ThreadPoolExecutor(6) as ex:
        for g, i, st in ex.map(G.gen, [(g, i) for g in (sys.argv[2:] or list(TAKES)) for i in range(1, n + 1)]):
            print(g, i, st, flush=True)
