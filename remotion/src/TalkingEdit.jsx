// Reusable talking-head edit in my style, driven entirely by a props JSON (see SKILL.md).
// Layers (bottom -> top):
//   camera group [ base video -> title "behind" text -> subject cutout (fgVideo) ]
//   -> title "front" text -> full-screen inserts -> pop-up tiles -> annotations
//   -> callouts -> caption blocks / captions -> SFX
import React from "react";
import { AbsoluteFill, OffthreadVideo, Img, Audio, Sequence, Loop, staticFile, useCurrentFrame,
  useVideoConfig, spring, interpolate, Easing } from "remotion";
import rough from "roughjs/bundled/rough.esm.js";
import "./fonts";

const SHADOW = "0 5px 14px rgba(0,0,0,0.55), 0 0 3px rgba(0,0,0,0.35)";
const STYLE = {
  caps:   { fontFamily: "Anton", fontWeight: 400, color: "#FFFFFF", size: 175, k: 0.43, upper: true },
  pink:   { fontFamily: "Inter", fontWeight: 700, color: "#F6C1DC", size: 150, k: 0.58 },
  yellow: { fontFamily: "Fraunces", fontWeight: 700, color: "#F2DC8C", size: 160, k: 0.56 },
  yellowItal: { fontFamily: "Fraunces", fontWeight: 700, fontStyle: "italic", color: "#F2DC8C", size: 160, k: 0.52 },
  pinkBlack: { fontFamily: "Inter", fontWeight: 900, color: "#F6C1DC", size: 150, k: 0.6 },
  hand:   { fontFamily: "Caveat", fontWeight: 700, color: "#FFFFFF", size: 110, k: 0.42 },
};
const f = (sec, fps) => Math.round(sec * fps);
const gen = rough.generator();

// ---------- entrance animations (per word / line / element) ----------
const useEnter = (startSec, anim = "none") => {
  const frame = useCurrentFrame(); const { fps } = useVideoConfig();
  const fr = frame - f(startSec, fps);
  if (anim === "none" || fr < 0) return { transform: "", opacity: fr < 0 ? 0 : 1 };
  const sp = spring({ frame: fr, fps, config: { damping: 12, stiffness: 240, mass: 0.6 } });
  if (anim === "fade")  return { transform: `translateY(${interpolate(fr, [0, 15], [10, 0], { extrapolateRight: "clamp" })}px)`, opacity: interpolate(fr, [0, 15], [0, 1], { extrapolateRight: "clamp" }) };
  if (anim === "pop")   return { transform: `scale(${interpolate(sp, [0, 1], [0.55, 1])})`, opacity: Math.min(1, fr / 2 + 0.3) };
  if (anim === "slam")  return { transform: `scale(${interpolate(sp, [0, 1], [1.6, 1])})`, opacity: Math.min(1, fr / 2 + 0.2) };
  if (anim === "rise")  return { transform: `translateY(${interpolate(sp, [0, 1], [90, 0])}px)`, opacity: Math.min(1, fr / 3) };
  if (anim === "drop")  return { transform: `translateY(${interpolate(sp, [0, 1], [-80, 0])}px)`, opacity: Math.min(1, fr / 3) };
  if (anim === "slideL") return { transform: `translateX(${interpolate(sp, [0, 1], [-140, 0])}px)`, opacity: Math.min(1, fr / 3) };
  if (anim === "slideR") return { transform: `translateX(${interpolate(sp, [0, 1], [140, 0])}px)`, opacity: Math.min(1, fr / 3) };
  if (anim === "spin")  return { transform: `rotate(${interpolate(sp, [0, 1], [-180, 0])}deg) scale(${sp})`, opacity: 1 };
  return { transform: "", opacity: 1 };
};

const Text = ({ it, width }) => {
  const s = { ...(STYLE[it.style] || STYLE.caps), ...(it.fontFamily ? { fontFamily: it.fontFamily } : {}),
    ...(it.fontWeight ? { fontWeight: it.fontWeight } : {}), ...(it.fontStyle ? { fontStyle: it.fontStyle } : {}),
    ...(it.upper != null ? { upper: it.upper } : {}), ...(it.k ? { k: it.k } : {}), ...(it.tshadow ? { tshadow: it.tshadow } : {}) };
  const text = s.upper ? it.text.toUpperCase() : it.text;
  const base = it.size || s.size;
  const size = it.noFit ? base : Math.min(base, (width * (it.maxW || 0.88)) / Math.max(1, text.length * s.k));
  const e = useEnter(it.appear ?? 0, it.anim);
  return (
    <div style={{ fontFamily: s.fontFamily, fontWeight: s.fontWeight, fontStyle: s.fontStyle || "normal",
      fontSize: size, lineHeight: it.lineHeight || 0.98, color: it.color || s.color, textShadow: it.shadow === false ? "none" : (s.tshadow || SHADOW),
      letterSpacing: it.tracking ?? (s.upper ? 1 : 0), whiteSpace: "nowrap", opacity: e.opacity,
      transform: `translate(${it.dx || 0}px, ${it.dy || 0}px) rotate(${it.rotate || 0}deg) ${e.transform}`,
      transformOrigin: "center", marginTop: it.gap || 0 }}>{it.spans ? it.spans.map((sp, i) => <span key={i} style={sp.color ? { color: sp.color } : undefined}>{s.upper ? sp.text.toUpperCase() : sp.text}</span>) : text}</div>
  );
};

// ---------- hand-drawn decorations (rough.js), drawn on over `draw` seconds ----------
const Rough = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig();
  const t = frame / fps; if (t < d.appear) return null;
  const prog = Math.min(1, (t - d.appear) / (d.draw || 0.25));
  const o = { seed: d.seed || 4, roughness: d.roughness ?? 1.4, stroke: d.color || "#FFFFFF", strokeWidth: d.width || 7 };
  const X = (v) => v * width, Y = (v) => v * height;
  let shapes = [];
  if (d.type === "underline") shapes = [gen.curve([[X(d.x0), Y(d.y)], [X((d.x0 + d.x1) / 2), Y(d.y) + 10], [X(d.x1), Y(d.y) - 6]], o)];
  if (d.type === "circle") shapes = [gen.ellipse(X(d.cx), Y(d.cy), X(d.w), Y(d.h), { ...o, disableMultiStroke: false })];
  if (d.type === "arrow") {
    const p = d.pts.map(([x, y]) => [X(x), Y(y)]);
    const [x1, y1] = p[p.length - 2], [x2, y2] = p[p.length - 1];
    const a = Math.atan2(y2 - y1, x2 - x1), L = d.head || 42;
    shapes = [gen.curve(p, o), ...[a + Math.PI - 0.5, a + Math.PI + 0.5].map((b) => gen.line(x2, y2, x2 + L * Math.cos(b), y2 + L * Math.sin(b), o))];
  }
  const paths = shapes.flatMap((sh) => gen.toPaths(sh));
  return (
    <svg width={width} height={height} style={{ position: "absolute", left: 0, top: 0, filter: "drop-shadow(0 3px 5px rgba(0,0,0,0.45))" }}>
      {paths.map((p, i) => (
        <path key={i} d={p.d} fill="none" stroke={p.stroke} strokeWidth={p.strokeWidth} strokeLinecap="round" strokeLinejoin="round"
          pathLength={1} strokeDasharray={1} strokeDashoffset={1 - prog} />))}
    </svg>
  );
};

// ---------- the her <- / -> me arrow: appears pointing back, spins to point forward ----------
const FlipArrow = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig();
  const t = frame / fps; if (t < d.at1) return null;
  const inSp = spring({ frame: frame - f(d.at1, fps), fps, config: { damping: 14, stiffness: 260 } });
  const flip = t < d.at2 ? 0 : spring({ frame: frame - f(d.at2, fps), fps, config: { damping: 15, stiffness: 320, mass: 0.5 } });
  const rot = 180 - 180 * flip;   // 180 = pointing left (back), 0 = pointing right (forward)
  const w = d.w * width, cx = d.cx * width, cy = d.cy * height;
  const o = { seed: 9, roughness: 1.3, stroke: d.color || "#FFFFFF", strokeWidth: 9 };
  const shaft = gen.toPaths(gen.curve([[-w / 2, 6], [-w / 6, -8], [w / 6, 6], [w / 2 - 6, 0]], o));
  const head = [gen.line(w / 2, 0, w / 2 - 44, -30, o), gen.line(w / 2, 0, w / 2 - 44, 30, o)].flatMap((h) => gen.toPaths(h));
  return (
    <svg width={width} height={height} style={{ position: "absolute", left: 0, top: 0, filter: "drop-shadow(0 3px 6px rgba(0,0,0,0.5))" }}>
      <g transform={`translate(${cx} ${cy}) rotate(${rot}) scale(${interpolate(inSp, [0, 1], [0.4, 1])})`}>
        {[...shaft, ...head].map((p, i) => <path key={i} d={p.d} fill="none" stroke={p.stroke} strokeWidth={p.strokeWidth} strokeLinecap="round" />)}
      </g>
    </svg>
  );
};

const DecorImg = ({ d }) => {
  const { width, height } = useVideoConfig(); const e = useEnter(d.appear || 0, d.anim || "pop");
  return <Img src={staticFile(d.src)} style={{ position: "absolute", left: d.x * width, top: d.y * height, width: d.w * width,
    transform: `translate(-50%,-50%) rotate(${d.rotate || 0}deg) ${e.transform}`, opacity: e.opacity }} />;
};

const Pop = ({ children, style }) => {
  const frame = useCurrentFrame(); const { fps } = useVideoConfig();
  const sc = spring({ frame, fps, config: { damping: 11, stiffness: 260, mass: 0.6 } });
  return <div style={{ ...style, transform: `${style.transform || ""} scale(${interpolate(sc, [0, 1], [0.6, 1])})`, opacity: Math.min(1, frame / 2 + 0.4) }}>{children}</div>;
};

const Media = ({ m }) => {
  const { fps } = useVideoConfig();
  const fill = { width: "100%", height: "100%", objectFit: "cover", objectPosition: m.position || "center" };
  if (m.type === "image") return <Img src={staticFile(m.src)} style={fill} />;
  const v = <OffthreadVideo src={staticFile(m.src)} muted={m.muted !== false} style={fill}
    startFrom={f(m.loopFrom || 0, fps)} endAt={m.loopTo ? f(m.loopTo, fps) : undefined} />;
  return m.loopTo ? <Loop durationInFrames={f(m.loopTo - (m.loopFrom || 0), fps)}>{v}</Loop> : v;
};

// camera: list of moves {start, end, from, to, ease:"snap"|"smooth", hold:true}; scale about the face
const cameraAt = (t, moves) => {
  let s = 1, ox = 0.5, oy = 0.35;
  for (const m of moves) {
    if (t < m.start || t >= (m.until ?? m.end)) continue;
    const p = Math.min(1, (t - m.start) / Math.max(0.001, m.end - m.start));
    const e = m.ease === "snap" ? Easing.out(Easing.cubic)(p) : Easing.inOut(Easing.sin)(p);
    s = m.from + (m.to - m.from) * e; ox = m.ox ?? ox; oy = m.oy ?? oy;
  }
  return { s, ox, oy };
};

const TitleLine = ({ l, width }) => {
  const e = useEnter(l.appear || 0, l.anim || "rise");
  return (
    <div style={{ position: "absolute", left: l.x != null ? l.x * 1080 : 0, right: l.x != null ? "auto" : 0, top: l.y * 1920,
      textAlign: l.x != null ? "left" : (l.align || "center"), padding: l.x != null ? 0 : `0 ${l.pad ?? 50}px`, opacity: e.opacity,
      transformOrigin: "top left", transform: `rotate(${l.rotate || 0}deg) ${e.transform} scaleY(${l.scaleY || 1})` }}>
      <span style={{ fontFamily: l.font, fontWeight: l.weight, fontSize: l.size, lineHeight: l.lineHeight || 0.86, color: l.color,
        letterSpacing: l.tracking || 0, textShadow: l.shadow || "0 6px 18px rgba(0,0,0,0.35)", whiteSpace: "nowrap" }}>{l.text}</span>
      {l.star && <span style={{ fontFamily: "Inter", fontWeight: 900, fontSize: l.size * 0.95, color: l.starColor || l.color,
        marginLeft: 10, display: "inline-block", ...useEnter(l.star, "spin") }}>★</span>}
    </div>
  );
};

export const TalkingEdit = ({ base, fgVideo, captions = [], blocks = [], title, title2, tiles = [], inserts = [],
  callouts = [], decor = [], camera = [], sfx = [] }) => {
  const { fps, width, height } = useVideoConfig();
  const frame = useCurrentFrame(); const t = frame / fps;
  const blk = blocks.find((b) => t >= b.start && t < b.end);
  const cap = blk ? null : captions.find((c) => t >= c.start && t < c.end);
  const cam = cameraAt(t, camera);
  const showTitle2 = title2 && t < title2.end;
  return (
    <AbsoluteFill style={{ backgroundColor: "black" }}>
      <AbsoluteFill style={{ transform: `scale(${cam.s})`, transformOrigin: `${cam.ox * 100}% ${cam.oy * 100}%` }}>
        <OffthreadVideo src={staticFile(base)} />
        {showTitle2 && title2.lines.filter((l) => l.layer === "behind").map((l, i) => <TitleLine key={`b${i}`} l={l} width={width} />)}
        {showTitle2 && fgVideo && (
          <Sequence from={0} durationInFrames={f(title2.end, fps)}>
            <OffthreadVideo src={staticFile(fgVideo)} transparent muted style={{ position: "absolute", width: "100%", height: "100%" }} />
          </Sequence>)}
      </AbsoluteFill>
      {showTitle2 && title2.lines.filter((l) => l.layer !== "behind").map((l, i) => <TitleLine key={`f${i}`} l={l} width={width} />)}

      {inserts.map((m, i) => (
        <Sequence key={`in${i}`} from={f(m.start, fps)} durationInFrames={f(m.end - m.start, fps)}>
          <AbsoluteFill><Media m={m} />
            {m.shade && <AbsoluteFill style={{ background: `linear-gradient(to top, rgba(20,14,8,${m.shade}) 0%, rgba(20,14,8,0) 42%)` }} />}
            {m.shadeTop && <AbsoluteFill style={{ background: `linear-gradient(to bottom, rgba(20,14,8,${m.shadeTop}) 0%, rgba(20,14,8,0) 30%)` }} />}
          </AbsoluteFill>
        </Sequence>))}

      {tiles.map((m, i) => (
        <Sequence key={`t${i}`} from={f(m.start, fps)} durationInFrames={f(m.end - m.start, fps)}>
          <Pop style={{ position: "absolute", left: m.x * width, top: m.y * height, width: m.w * width, height: m.h * height,
            borderRadius: 28, overflow: "hidden", boxShadow: "0 10px 28px rgba(0,0,0,0.45)", transformOrigin: m.origin || "center",
            transform: `rotate(${m.rotate || 0}deg)` }}>
            <Media m={m} />
          </Pop>
        </Sequence>))}

      {decor.filter((d) => t >= (d.appear ?? d.at1 ?? 0) && t < d.end).map((d, i) =>
        d.type === "flipArrow" ? <FlipArrow key={`d${i}`} d={d} /> :
        d.type === "img" ? <DecorImg key={`d${i}`} d={d} /> :
        d.type === "text" ? (
          <div key={`d${i}`} style={{ position: "absolute", left: d.x * width, top: d.y * height, transform: "translate(-50%,-50%)" }}>
            <Text it={d} width={width} />
          </div>) : <Rough key={`d${i}`} d={d} />)}

      {callouts.map((c, i) => (
        <Sequence key={`c${i}`} from={f(c.start, fps)} durationInFrames={f(c.end - c.start, fps)}>
          <Pop style={{ position: "absolute", left: c.x * width, top: c.y * height, width: c.w * width, transformOrigin: "right center" }}>
            <div style={{ fontFamily: c.font || "Inter", fontWeight: c.weight || 700, fontSize: c.size || 70, color: c.color || "#F6C1DC",
              textShadow: SHADOW, textAlign: c.align || "right", lineHeight: 1.05, transform: `rotate(${c.rotate || 0}deg)` }}>{c.text}</div>
            {c.arrow && <Img src={staticFile(`graphics/${c.arrow}.png`)} style={{ width: c.arrowW || 330, marginLeft: c.arrowX || 0, marginTop: 6 }} />}
          </Pop>
        </Sequence>))}

      {blk && (
        <div style={{ position: "absolute", left: 0, right: 0, top: `${blk.y * 100}%`, transform: `translateY(-50%) rotate(${blk.rotate || 0}deg)`,
          display: "flex", flexDirection: "column", alignItems: blk.align || "center", padding: "0 50px" }}>
          {blk.items.filter((it) => t >= (it.appear ?? blk.start) && t < (it.until ?? blk.end)).map((it, i) => <Text key={i} it={it} width={width} />)}
        </div>)}

      {cap && (
        <div style={{ position: "absolute", left: 0, right: 0, top: `${cap.y * 100}%`, transform: "translateY(-50%)",
          display: "flex", justifyContent: "center", padding: "0 40px" }}>
          <Text it={{ ...cap, appear: cap.start, size: (STYLE[cap.style] || STYLE.caps).size * (cap.scale || 1) }} width={width} />
        </div>)}

      {sfx.map((s, i) => (
        <Sequence key={`s${i}`} from={f(s.t, fps)} durationInFrames={Math.max(1, f(s.dur ?? 1.6, fps))}>
          <Audio src={staticFile(`sfx/${s.name}.wav`)} volume={s.volume ?? 0.25} />
        </Sequence>))}
    </AbsoluteFill>
  );
};
