// Généré par scripts/build_tokens.py depuis design-system/brands/<marque>/tokens.json — ne pas éditer.
// Usage : import {theme, ease, sec} from "./theme";
//   interpolate(frame, [0, sec(theme.motion.duration.base)], [0, 1], {easing: ease.enter, extrapolateLeft: "clamp", extrapolateRight: "clamp"})
//   spring({frame, fps, config: theme.motion.spring.snappy})
import { Easing } from "remotion";

export const theme = {
  name: "Entreprise \u2014 charte provisoire",
  colors: {
    paper: "#F7F6F3",
    paper2: "#EEECE7",
    paper3: "#E2DFD8",
    ink: "#16181D",
    ink2: "#3A3D45",
    muted: "#5E616B",
    rule: "#D3D0C8",
    accent: "#1F4FD8",
    accentInk: "#FFFFFF",
    focus: "#1F4FD8"
  },
  fonts: {
    display: { family: "Inter", weight: 800, stack: "\"Inter\", system-ui, sans-serif", file: null },
    body: { family: "Inter", weight: 400, stack: "\"Inter\", system-ui, sans-serif", file: null },
    mono: { family: "JetBrains Mono", weight: 500, stack: "\"JetBrains Mono\", ui-monospace, monospace", file: null }
  },
  radius: {"card": 6, "pill": 6},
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
  video: {"fps": 30, "formats": {"landscape": [1920, 1080], "vertical": [1080, 1920], "square": [1080, 1080], "portrait": [1080, 1350]}, "safe": {"action": 0.9, "title": 0.8}, "loudness": {"lufs": -14, "true_peak": -1}, "captions": {"font": "body", "weight": 700, "size_px_1080": 72, "position": "bottom", "animate": "pop", "max_words": 4, "box": false, "outline_px": 2}, "logo": {"file": null, "position": "top-right", "opacity": 0.9, "width_px_1080": 160}, "texture": {"grain": 0.04, "vignette": 0.25}},
} as const;

export const ease = {
    standard: Easing.bezier(0.2, 0.0, 0.0, 1.0),
    enter: Easing.bezier(0.16, 1.0, 0.3, 1.0),
    exit: Easing.bezier(0.7, 0.0, 0.84, 0.0),
    emphasis: Easing.bezier(0.34, 1.56, 0.64, 1.0)
};

/** Secondes → frames au fps du design system (préférer useVideoConfig().fps dans un composant). */
export const sec = (s: number, fps: number = theme.video.fps) => Math.round(s * fps);
