"""
Seed documents for the RAG layer.

Two document types, two chunking philosophies:

1. STYLE_GUIDES - short, self-contained entries (one per visual_style /
   caption_tone combination idea). Kept as ONE CHUNK PER ENTRY: style
   guidance is only useful as a whole paragraph of cohesive advice, splitting
   it further would destroy the cohesive "voice" the storyboard writer needs
   to imitate. Retrieval key = style/tone keywords.

2. REMOTION_SNIPPETS - code reference. Chunked PER FUNCTION/COMPONENT
   EXAMPLE (one chunk = one usable code unit: imports + a single composable
   snippet), because the script generator and compiler-fixer need to pull
   a single drop-in example matching an error or a specific API, not a
   whole-document blob. Each chunk is independently runnable/copy-pasteable.
"""

STYLE_GUIDES = [
    {
        "id": "style-cinematic",
        "metadata": {"type": "style_guide", "visual_style": "cinematic"},
        "text": (
            "Cinematic style: favor slow Ken Burns zooms (1.0 -> 1.08 scale over "
            "the full scene duration), long crossfade transitions (600-900ms), "
            "letterboxed 2.39:1 bars for a film feel, low caption density - one "
            "short line per scene at most, serif or condensed sans typography, "
            "warm or desaturated grading, scenes held 3-5s minimum so the "
            "audience can breathe."
        ),
    },
    {
        "id": "style-upbeat",
        "metadata": {"type": "style_guide", "visual_style": "upbeat"},
        "text": (
            "Upbeat style: fast hard-cuts (0.8-1.5s per scene), punchy zoom-in "
            "pop transitions, bold sans-serif captions with color accents and "
            "scale-in entrance animation, high-contrast or saturated grading, "
            "captions can include short exclamatory phrases, beat-synced cut "
            "timing if music is implied."
        ),
    },
    {
        "id": "style-corporate",
        "metadata": {"type": "style_guide", "visual_style": "corporate"},
        "text": (
            "Corporate style: subtle crossfades only (300-400ms), no aggressive "
            "zooms - static or very slight pan, clean sans-serif captions in a "
            "lower-third band, neutral or cool color grading, consistent "
            "scene duration (4s each) for a polished, professional rhythm, "
            "minimal text, no playful language."
        ),
    },
    {
        "id": "style-minimal",
        "metadata": {"type": "style_guide", "visual_style": "minimal"},
        "text": (
            "Minimal style: hard-cuts or very short crossfades, no camera "
            "motion, no captions or at most a single title card, generous "
            "negative space, neutral grading, let the imagery speak without "
            "decoration."
        ),
    },
    {
        "id": "style-documentary",
        "metadata": {"type": "style_guide", "visual_style": "documentary"},
        "text": (
            "Documentary style: moderate pacing, slow pans rather than zooms, "
            "captions used as factual labels (location/name/time) rather than "
            "emotional copy, desaturated or neutral grading, crossfade "
            "transitions around 500ms."
        ),
    },
    {
        "id": "tone-emotional",
        "metadata": {"type": "style_guide", "caption_tone": "emotional"},
        "text": (
            "Emotional caption tone: short, intimate phrases referencing "
            "feeling and connection (e.g. 'forever starts here'), serif or "
            "script-adjacent fonts, slow fade-in, never more than 6-8 words "
            "per caption."
        ),
    },
    {
        "id": "tone-bold",
        "metadata": {"type": "style_guide", "caption_tone": "bold"},
        "text": (
            "Bold caption tone: short punchy declaratives in all-caps or "
            "large weight, high color contrast against the background, "
            "scale/pop-in entrance, can use exclamation points."
        ),
    },
    {
        "id": "tone-professional",
        "metadata": {"type": "style_guide", "caption_tone": "professional"},
        "text": (
            "Professional caption tone: factual, sentence case, no emoji or "
            "exclamation marks, consistent placement (lower third), simple "
            "fade transitions, brand-safe color choices."
        ),
    },
]

REMOTION_SNIPPETS = [
    {
        "id": "remotion-composition-register",
        "metadata": {"type": "remotion_snippet", "topic": "registerRoot"},
        "text": (
            "// src/index.ts\n"
            "import { registerRoot } from 'remotion';\n"
            "import { ReelComposition } from './ReelComposition';\n"
            "registerRoot(ReelComposition);\n"
        ),
    },
    {
        "id": "remotion-composition-definition",
        "metadata": {"type": "remotion_snippet", "topic": "Composition"},
        "text": (
            "// Defining a Composition (entry React component)\n"
            "import { Composition } from 'remotion';\n"
            "import { Reel } from './Reel';\n\n"
            "export const ReelComposition: React.FC = () => (\n"
            "  <Composition\n"
            "    id=\"Reel\"\n"
            "    component={Reel}\n"
            "    durationInFrames={600}\n"
            "    fps={30}\n"
            "    width={1080}\n"
            "    height={1920}\n"
            "  />\n"
            ");\n"
        ),
    },
    {
        "id": "remotion-sequence",
        "metadata": {"type": "remotion_snippet", "topic": "Sequence"},
        "text": (
            "// Sequence places a child at a frame offset for a fixed duration\n"
            "import { Sequence } from 'remotion';\n\n"
            "<Sequence from={90} durationInFrames={120}>\n"
            "  <Scene image=\"photo2.jpg\" caption=\"Golden hour\" />\n"
            "</Sequence>\n"
        ),
    },
    {
        "id": "remotion-img",
        "metadata": {"type": "remotion_snippet", "topic": "Img-staticFile"},
        "text": (
            "// Loading a local image asset\n"
            "import { Img, staticFile } from 'remotion';\n\n"
            "<Img src={staticFile('photo1.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />\n"
        ),
    },
    {
        "id": "remotion-ken-burns",
        "metadata": {"type": "remotion_snippet", "topic": "ken-burns-interpolate"},
        "text": (
            "// Ken Burns zoom using interpolate + useCurrentFrame\n"
            "import { interpolate, useCurrentFrame, useVideoConfig } from 'remotion';\n\n"
            "const frame = useCurrentFrame();\n"
            "const { durationInFrames } = useVideoConfig();\n"
            "const scale = interpolate(frame, [0, durationInFrames], [1, 1.08], { extrapolateRight: 'clamp' });\n"
            "// apply: style={{ transform: `scale(${scale})` }}\n"
        ),
    },
    {
        "id": "remotion-crossfade",
        "metadata": {"type": "remotion_snippet", "topic": "crossfade-opacity"},
        "text": (
            "// Crossfade transition using opacity interpolation across the\n"
            "// overlap window between two adjacent Sequences\n"
            "import { interpolate, useCurrentFrame } from 'remotion';\n\n"
            "const frame = useCurrentFrame();\n"
            "const opacity = interpolate(frame, [0, 15], [0, 1], { extrapolateRight: 'clamp' });\n"
            "// apply: style={{ opacity }}\n"
        ),
    },
    {
        "id": "remotion-caption-text",
        "metadata": {"type": "remotion_snippet", "topic": "caption-overlay-AbsoluteFill"},
        "text": (
            "// Overlaying a caption using AbsoluteFill\n"
            "import { AbsoluteFill } from 'remotion';\n\n"
            "<AbsoluteFill style={{ justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 80 }}>\n"
            "  <div style={{ color: 'white', fontSize: 48, fontFamily: 'sans-serif' }}>{caption}</div>\n"
            "</AbsoluteFill>\n"
        ),
    },
    {
        "id": "remotion-common-error-undefined-staticfile",
        "metadata": {"type": "remotion_snippet", "topic": "error-staticFile-not-found"},
        "text": (
            "// Common error: 'staticFile: could not find file' usually means the\n"
            "// image path is missing the public/ prefix or has an extension typo.\n"
            "// Fix: ensure images live under remotion/public/ and staticFile('name.jpg')\n"
            "// matches the filename exactly (case-sensitive).\n"
        ),
    },
    {
        "id": "remotion-common-error-hooks-outside-component",
        "metadata": {"type": "remotion_snippet", "topic": "error-hooks-rules"},
        "text": (
            "// Common error: 'useCurrentFrame can only be called inside a component\n"
            "// rendered by Remotion'. Fix: move the hook call inside the React\n"
            "// functional component body, not in a helper function or module scope.\n"
        ),
    },
    {
        "id": "remotion-render-cli",
        "metadata": {"type": "remotion_snippet", "topic": "render-cli"},
        "text": (
            "// Rendering from the CLI\n"
            "// npx remotion render src/index.ts Reel out/reel.mp4\n"
        ),
    },
]
