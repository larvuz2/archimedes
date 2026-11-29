# Marlin: photoreal look bible (locked)

The client asked (29 Nov) to start replacing the Blender previz with photoreal footage. Every generated shot uses the same look block in its prompt, word for word, so the shots cut together. The text below is the source; `scripts/seedance_v61.py` reads it from here (the block between the `LOOK` markers).

<!-- LOOK -->
LOOK (locked for every shot in this film): Night on the open ocean under a bright moon. Moonlight is the only key light: cool silver-blue, hard and directional, coming from where the moon is in the reference, laying a bright glittering moon path across the water. No artificial lights anywhere on the boats; they run dark. Clear night sky with a few faint stars and a thin haze on the horizon. Colour: a cool steel-blue and deep-navy palette, desaturated, with inky near-black shadows that still hold detail, and bright silver specular highlights on wet hulls, spray and wave crests. No warm tones, except a faint amber glow of a distant coastline when the coast is in view. Sea: dark and heavy, a 1-2 metre wind-driven chop with white water and backlit spray. Camera: shot on an ARRI Alexa 35 with spherical prime lenses, a natural high-dynamic-range low-light exposure, fine organic film grain, 180-degree-shutter motion blur and a subtle vignette. Real-world documentary and military realism: not stylized, not CGI, not a video game, no lens flares, no bloom.
<!-- /LOOK -->

## Assets

- **Go-fast (target boat):** `public/frames/v2/a01.jpg`. It is a low, fast, dark smuggling boat:
  - a matte gunmetal hull with a wet sheen
  - black tarp-wrapped bales strapped down along the deck
  - outboard engines
  - three crew in dark clothing
  
  In the previz the hull is a low, open boat with no T-top. Generated shots keep the hull silhouette from the previz plate and take the materials, cargo and crew from the image.

- **Marlin:** `public/assets/models/marlin-reference-sheet-gray.jpg`. This is the defense-gray version of the client's AI reference sheet, and it's what the Blender model follows. The prompt asks for the sheet's design exactly: long, low, rounded hull; ring duct with a three-bladed propeller; mast with a crossbar and antenna; swept tail fin. It also asks for a real, full-size vessel: matte dark-grey composite, wet sheen, no markings, no lights, nobody on board. The satcom panel is a flat, square, light-grey Starlink-style antenna flush on the forward deck. It's described in text, not shown as a reference image: the client's image of it carries an annotation.

## Rules for every generation

- Use the Blender plate as the video reference. Match its camera position, lens, framing, movement and timing frame for frame, and its exact duration.
- Audio: NO MUSIC, only diegetic effects (engines, hull slam, water, spray, wind). The effects may be used in the mix.
- No text, captions, logos or watermarks.
