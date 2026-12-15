"""Prints the CSS that gives every UI emoji its own icon (DESIGN.md condition 2), for the Toy Box style
block in index.html. Each emoji the page wraps in .bpi[data-e] > .eg gets its glyph clipped away (it keeps
its space and stays readable text) and the icon painted over the same box.

python art/tools/icon_rules.py > rules.css"""
import os

ICON = 'art/ui/icons/'
EMOJI = {  # emoji -> icon file (art/ui/icons/<name>.webp)
    # moves
    '🪀': 'yoyo', '🏎️': 'racecar', '🎇': 'sparkler', '💓': 'heart', '🎢': 'coaster', '🌊': 'wave', '🪩': 'discoball',
    '🎡': 'ferris', '🐘': 'elephant', '🍮': 'pudding', '🫨': 'shaky', '🕺': 'dancer', '👻': 'ghost', '🤸': 'tumbler',
    '🧨': 'firecracker', '💥': 'boom', '🍂': 'leaves', '🎬': 'clapper', '🛸': 'ufo', '🕶️': 'shades', '🦸': 'hero',
    '📺': 'tv', '🎠': 'carousel', '🀄': 'domino', '🪂': 'parachute', '☄️': 'comet', '🎭': 'masks', '👣': 'feet',
    '🎰': 'slot', '🎆': 'firework',
    # looks
    '🌈': 'rainbow', '🍬': 'candy', '🫧': 'bubbles', '✏️': 'pencil', '🌃': 'nightcity', '🪙': 'coin', '🌉': 'bridge',
    '〰️': 'wavy', '🦄': 'unicorn', '🍭': 'lollipop', '🔥': 'flame', '🧊': 'icecube', '🌌': 'galaxy', '🍩': 'donut',
    '🐯': 'tiger', '🍉': 'melon', '🫠': 'melting', '🌋': 'volcano', '💎': 'gem', '🍫': 'choco', '🦕': 'longneck',
    # scenes
    '🎲': 'dice', '☀️': 'sun', '🐠': 'fish', '🌅': 'sunset', '⛄': 'snowman', '🌷': 'tulip', '🎉': 'popper',
    '🏰': 'castle', '🏴‍☠️': 'pirateflag', '🦁': 'lion', '🚂': 'train', '🌆': 'citydusk', '🤖': 'robot', '🐉': 'dragon',
    '🦖': 'trex', '🐧': 'penguin', '👨‍🚀': 'astronaut', '🐞': 'ladybird',
    # dialogs, booth, camera, toasts, the emoji pane's controls
    '🖼️': 'picture', '✂️': 'scissors', '🟩': 'green', '🎯': 'target', '🎞️': 'film', '✅': 'check', '⬇️': 'down',
    '📤': 'share', '↩️': 'back', '↔️': 'leftright', '🔄': 'flip', '🏆': 'trophy', '😢': 'sad', '🌐': 'globe',
    '🗑️': 'trash', '🎥': 'moviecam', '📌': 'pin', '🙈': 'monkey', '✍️': 'pencil', '📸': 'camera', '📷': 'camera',
    '🌟': 'star', '⭐': 'star', '🔍': 'magnifier', '▶️': 'play', '⏸️': 'pause', '🔀': 'shuffle', '➡️': 'arrow',
    '🔊': 'speaker-on', '🔇': 'speaker-off', '🐢': 'turtle', '⏱': 'stopwatch', '🎨': 'palette', '🏞️': 'landscape',
    '😀': 'smiley', '🎛️': 'sliders', '🧱': 'brick', '🚀': 'rocket', '🏀': 'ball', '🌀': 'spiral', '🪄': 'wand',
    '🎈': 'balloon', '🌱': 'sprout', '🪧': 'sign', '⌨️': 'keyboard', '🌧️': 'rain', '🦘': 'kangaroo', '🌪️': 'tornado',
    '🐍': 'snake', '🧲': 'magnet', '✨': 'sparkle', '👇': 'point',
}


def forms(e):
    """The emoji as written and without its variation selector, so either spelling finds the icon."""
    vs = '\N{VARIATION SELECTOR-16}'
    out = [e]
    if vs in e:
        out.append(e.replace(vs, ''))
    elif len(e) == 1 and ord(e) < 0x1F000:  # the older symbols are drawn as text without it
        out.append(e + vs)
    return out


def rules(skip=()):
    lines = []
    for e, name in EMOJI.items():
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ui', 'icons', name + '.webp')
        assert os.path.exists(path), path
        for f in forms(e):
            if f in skip:
                continue
            lines.append(f'.bpi[data-e="{f}"] > .eg {{ clip-path: inset(50%); }} '
                         f'.bpi[data-e="{f}"]::before {{ background-image: url({ICON}{name}.webp); }}')
    return lines


if __name__ == '__main__':
    import sys
    sys.stdout.reconfigure(encoding='utf-8')
    print('\n'.join(rules(skip=sys.argv[1:])))
