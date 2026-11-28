// Reusable talking-head edit in my style, driven entirely by a props JSON (see SKILL.md).
// Layers (bottom -> top): base video (already cut, zoomed, with inserted clips + audio)
// -> full-screen inserts -> pop-up grid tiles -> title card -> callouts -> captions -> SFX.
import React from "react";
import { AbsoluteFill, OffthreadVideo, Img, Audio, Sequence, Loop, staticFile, useCurrentFrame,
  useVideoConfig, spring, interpolate } from "remotion";
import "./fonts";

const SHADOW = "0 5px 14px rgba(0,0,0,0.55), 0 0 3px rgba(0,0,0,0.35)";
const STYLE = {
  // Ref B main captions: big white, tall/narrow all caps
  caps:   { fontFamily: "Anton", fontWeight: 400, color: "#FFFFFF", size: 175, k: 0.43, upper: true },
  // Ref B accents: pink sans / pale yellow serif, always lowercase
  pink:   { fontFamily: "Inter", fontWeight: 700, color: "#F6C1DC", size: 150, k: 0.58 },
  yellow: { fontFamily: "Fraunces", fontWeight: 700, color: "#F2DC8C", size: 160, k: 0.56 },
};
const f = (sec, fps) => Math.round(sec * fps);

const Caption = ({ c, width }) => {
  const s = STYLE[c.style] || STYLE.caps;
  const text = s.upper ? c.text.toUpperCase() : c.text.toLowerCase();
  const size = Math.min(s.size * (c.scale || 1), (width * 0.88) / Math.max(1, text.length * s.k));   // shrink long words to fit
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: `${c.y * 100}%`, transform: "translateY(-50%)",
      textAlign: "center", fontFamily: s.fontFamily, fontWeight: s.fontWeight, fontSize: size, lineHeight: 1,
      color: s.color, textShadow: SHADOW, letterSpacing: s.upper ? 1 : 0, padding: "0 40px" }}>{text}</div>
  );
};

const Pop = ({ children, style }) => {
  const frame = useCurrentFrame(); const { fps } = useVideoConfig();
  const sc = spring({ frame, fps, config: { damping: 11, stiffness: 260, mass: 0.6 } });   // fast pop with a tiny overshoot
  return <div style={{ ...style, transform: `scale(${interpolate(sc, [0, 1], [0.6, 1])})`, opacity: Math.min(1, frame / 2 + 0.4) }}>{children}</div>;
};

const Media = ({ m }) => {
  const { fps } = useVideoConfig();
  const fill = { width: "100%", height: "100%", objectFit: "cover", objectPosition: m.position || "center" };
  if (m.type === "image") return <Img src={staticFile(m.src)} style={fill} />;
  const v = <OffthreadVideo src={staticFile(m.src)} muted={m.muted !== false} style={fill}
    startFrom={f(m.loopFrom || 0, fps)} endAt={m.loopTo ? f(m.loopTo, fps) : undefined} />;
  return m.loopTo ? <Loop durationInFrames={f(m.loopTo - (m.loopFrom || 0), fps)}>{v}</Loop> : v;
};

export const TalkingEdit = ({ base, captions = [], title, tiles = [], inserts = [], callouts = [], sfx = [] }) => {
  const { fps, width, height } = useVideoConfig();
  const frame = useCurrentFrame(); const t = frame / fps;
  const cap = captions.find((c) => t >= c.start && t < c.end);
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <OffthreadVideo src={staticFile(base)} />

      {inserts.map((m, i) => (
        <Sequence key={`in${i}`} from={f(m.start, fps)} durationInFrames={f(m.end - m.start, fps)}>
          <AbsoluteFill><Media m={m} /></AbsoluteFill>
        </Sequence>))}

      {tiles.map((m, i) => (
        <Sequence key={`t${i}`} from={f(m.start, fps)} durationInFrames={f(m.end - m.start, fps)}>
          <Pop style={{ position: "absolute", left: m.x * width, top: m.y * height, width: m.w * width, height: m.h * height,
            borderRadius: 28, overflow: "hidden", boxShadow: "0 10px 28px rgba(0,0,0,0.45)", transformOrigin: m.origin || "center" }}>
            <Media m={m} />
          </Pop>
        </Sequence>))}

      {title && t < title.end && (
        <div style={{ position: "absolute", top: title.y * height, left: 0, right: 0, textAlign: "center" }}>
          <div style={{ fontFamily: "Instrument Serif", fontStyle: "italic", fontSize: title.size || 118, lineHeight: 0.98,
            color: title.color || "#F6C1DC", padding: "0 90px",
            textShadow: "0 3px 6px rgba(0,0,0,0.7), 0 0 18px rgba(0,0,0,0.45), 0 0 2px rgba(0,0,0,0.8)" }}>{title.text}</div>
          <Img src={staticFile("graphics/sparkle_cluster.png")} style={{ position: "absolute", left: 36, top: -36, width: 120,
            opacity: interpolate((frame % 24) / 24, [0, 0.5, 1], [0.65, 1, 0.65]) }} />
          <Img src={staticFile("graphics/camera_sticker.png")} style={{ position: "absolute", right: 30, top: (title.size || 118) * 1.2,
            width: 150, transform: "rotate(8deg)" }} />
        </div>)}

      {callouts.map((c, i) => (
        <Sequence key={`c${i}`} from={f(c.start, fps)} durationInFrames={f(c.end - c.start, fps)}>
          <Pop style={{ position: "absolute", left: c.x * width, top: c.y * height, width: c.w * width, transformOrigin: "right center" }}>
            <div style={{ fontFamily: "Inter", fontWeight: 700, fontSize: c.size || 70, color: c.color || "#F6C1DC",
              textShadow: SHADOW, textAlign: c.align || "right", lineHeight: 1.05 }}>{c.text}</div>
            {c.arrow && <Img src={staticFile(`graphics/${c.arrow}.png`)} style={{ width: c.arrowW || 330, marginLeft: c.arrowX || 0, marginTop: 6 }} />}
          </Pop>
        </Sequence>))}

      {cap && <Caption c={cap} width={width} />}

      {sfx.map((s, i) => (
        <Sequence key={`s${i}`} from={f(s.t, fps)} durationInFrames={f(1.5, fps)}>
          <Audio src={staticFile(`sfx/${s.name}.wav`)} volume={s.volume ?? 0.25} />
        </Sequence>))}
    </AbsoluteFill>
  );
};
