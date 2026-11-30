// Généré par scripts/build_tokens.py depuis design-system/brands/<marque>/tokens.json — ne pas éditer.
// Usage : import {theme, ease, sec} from "./theme";
//   interpolate(frame, [0, sec(theme.motion.duration.base)], [0, 1], {easing: ease.enter, extrapolateLeft: "clamp", extrapolateRight: "clamp"})
//   spring({frame, fps, config: theme.motion.spring.snappy})
import { Easing } from "remotion";

export const theme = {
  name: "Adoma \u2014 charte entreprise",
  colors: {
    paper: "#FFFFFF",
    paper2: "#F2F2F2",
    paper3: "#D9D9D9",
    ink: "#272727",
    ink2: "#4B4B4B",
    muted: "#4B4B4B",
    rule: "#D9D9D9",
    accent: "#E30613",
    accentInk: "#FFFFFF",
    focus: "#B91818"
  },
  fonts: {
    display: { family: "Anek Latin", weight: 700, stack: "\"Anek Latin\", Arial, sans-serif", file: "assets/fonts/AnekLatin-Bold.ttf" },
    body: { family: "Inter", weight: 400, stack: "\"Inter\", Arial, sans-serif", file: "assets/fonts/Inter-Regular.ttf" },
    mono: { family: "JetBrains Mono", weight: 500, stack: "\"JetBrains Mono\", ui-monospace, monospace", file: null }
  },
  radius: {"card": 3, "pill": 3},
  motion: {
    character: "calm",
    current: "left",
    duration: {"fast": 0.2, "base": 0.45, "slow": 0.8, "exit": 0.3},
    stagger: 0.08,
    spring: {
    snappy: {"damping": 20, "stiffness": 220, "mass": 1},
    smooth: {"damping": 200, "stiffness": 100, "mass": 1},
    bouncy: {"damping": 10, "stiffness": 120, "mass": 0.8}
    },
  },
  video: {"fps": 30, "formats": {"landscape": [1920, 1080], "vertical": [1080, 1920], "square": [1080, 1080], "portrait": [1080, 1350]}, "safe": {"action": 0.9, "title": 0.8}, "loudness": {"lufs": -14, "true_peak": -1}, "captions": {"font": "body", "weight": 700, "size_px_1080": 72, "position": "bottom", "animate": "pop", "max_words": 4, "box": false, "outline_px": 2}, "logo": {"file": "assets/logos/cdc-habitat-adoma.png", "position": "top-right", "opacity": 1.0, "width_px_1080": 220}, "texture": {"grain": 0.0, "vignette": 0.0}},
} as const;

export const ease = {
    standard: Easing.bezier(0.2, 0.0, 0.0, 1.0),
    enter: Easing.bezier(0.16, 1.0, 0.3, 1.0),
    exit: Easing.bezier(0.7, 0.0, 0.84, 0.0),
    emphasis: Easing.bezier(0.34, 1.56, 0.64, 1.0)
};

/** Secondes → frames au fps du design system (préférer useVideoConfig().fps dans un composant). */
export const sec = (s: number, fps: number = theme.video.fps) => Math.round(s * fps);
