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


// ---------- simple outline drawings: meals -> groceries -> leftovers become more meals (no specific foods) ----------
const ICON = {
  plate: (c) => <g><circle cx="50" cy="50" r="31" /><circle cx="50" cy="50" r="20" opacity="0.7" /><path d="M10 26 V46 M6 26 V38 Q6 46 10 46 Q14 46 14 38 V26 M10 46 V76" /><path d="M90 26 Q82 36 86 52 H90 V76" /></g>,
  milk: (c, fill) => <g>{fill != null && <rect x="31" y={40 + 51 * (1 - fill)} width="38" height={51 * fill} fill={c} stroke="none" opacity="0.5" />}<path d="M30 40 L38 22 H62 L70 40 V92 H30 Z" /><path d="M30 40 H70 M38 22 L46 40" /><rect x="43" y="12" width="14" height="10" rx="2" /></g>,
  bread: (c, fill) => <g>{fill != null && <rect x="19" y={40 + 41 * (1 - fill)} width="62" height={41 * fill} fill={c} stroke="none" opacity="0.5" />}<path d="M18 82 V50 Q14 34 32 32 Q50 20 68 32 Q86 34 82 50 V82 Z" /><path d="M36 46 V72 M50 44 V72 M64 46 V72" opacity="0.7" /></g>,
  apple: (c, fill) => <g>{fill != null && <clipPath id="apl"><rect x="0" y={34 + 58 * (1 - fill)} width="100" height="100" /></clipPath>}{fill != null && <path clipPath="url(#apl)" d="M50 34 Q30 22 20 40 Q10 62 26 82 Q38 96 50 88 Q62 96 74 82 Q90 62 80 40 Q70 22 50 34 Z" fill={c} stroke="none" opacity="0.5" />}<path d="M50 34 Q30 22 20 40 Q10 62 26 82 Q38 96 50 88 Q62 96 74 82 Q90 62 80 40 Q70 22 50 34 Z" /><path d="M50 34 Q50 22 56 12" /><path d="M54 22 Q66 10 76 16 Q68 28 54 22 Z" /></g>,
  bag: (c) => <g><path d="M20 38 H80 L74 92 H26 Z" /><path d="M36 38 V30 Q36 16 50 16 Q64 16 64 30 V38" /><path d="M40 60 Q50 52 60 60" opacity="0.7" /></g>,
};
const Icon = ({ kind, size, color, fill, style }) => (
  <svg viewBox="0 0 100 100" width={size} height={size} style={{ overflow: "visible", filter: "drop-shadow(0 2px 3px rgba(20,12,6,0.75)) drop-shadow(0 0 10px rgba(20,12,6,0.35))", ...style }}
    fill="none" stroke={color} strokeWidth="4.2" strokeLinecap="round" strokeLinejoin="round">{ICON[kind](color, fill)}</svg>);
const Leftovers = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig(); const t = frame / fps;
  const C = d.color || "#F2E3A6"; const S = d.size || 104;
  const out = (a, b) => clamp01((b - t) / 0.18) * clamp01((t - a) / 0.01);   // fade out just before b
  const ph = t < d.p2 ? 1 : t < d.p3 ? 2 : 3;
  const lab = { 1: "Meals", 2: "Groceries", 3: null }[ph];
  const row = (items) => <div style={{ display: "flex", gap: S * 0.22, alignItems: "flex-end", justifyContent: "center" }}>{items}</div>;
  const LAB = { fontFamily: "Josefin Sans", fontWeight: 600, fontSize: d.labelSize || 44, color: C, letterSpacing: 1.5, whiteSpace: "nowrap",
    textShadow: "0 2px 6px rgba(20,12,6,0.8), 0 0 16px rgba(20,12,6,0.45)" };
  let body;
  if (ph === 1) body = row(d.platesAt.map((a, i) => <div key={i} style={popAt(t, a)}><Icon kind="plate" size={S} color={C} /></div>));
  else if (ph === 2) body = row(["milk", "bread", "apple", "bag"].map((k, i) => <div key={k} style={popAt(t, d.p2 + i * 0.12)}><Icon kind={k} size={S} color={C} fill={null} /></div>));
  else {
    const drain = 1 - 0.5 * clamp01((t - d.p3) / 0.5);   // full -> half left
    body = row([
      ...["milk", "bread", "apple"].map((k) => <div key={k}><Icon kind={k} size={S * 0.92} color={C} fill={drain} /></div>),
      <div key="ar" style={{ ...popAt(t, d.arrowAt), alignSelf: "center" }}><svg viewBox="0 0 100 60" width={S * 0.7} height={S * 0.42} style={{ overflow: "visible", filter: "drop-shadow(0 2px 3px rgba(20,12,6,0.75))" }}
        fill="none" stroke={C} strokeWidth="5" strokeLinecap="round" strokeLinejoin="round"><path d={`M8 30 H${8 + 80 * clamp01((t - d.arrowAt) / 0.3)}`} />{t > d.arrowAt + 0.25 && <path d="M70 14 L88 30 L70 46" />}</svg></div>,
      ...d.newAt.map((a, i) => <div key={`p${i}`} style={popAt(t, a)}><Icon kind="plate" size={S} color={C} /></div>)]);
  }
  const fadeEnd = clamp01((d.end - t) / 0.2);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: d.y * height, transform: "translate(0,-50%)", display: "flex", flexDirection: "column",
      alignItems: "center", gap: 14, opacity: fadeEnd }}>
      {body}
      <div style={{ ...LAB, ...(ph === 3 ? popAt(t, d.arrowAt) : popAt(t, ph === 1 ? d.platesAt[0] : d.p2)) }}>
        {ph === 3 ? "Leftovers become more meals" : lab}</div>
    </div>);
};

const Text = ({ it, width }) => {
  const s = { ...(STYLE[it.style] || STYLE.caps), ...(it.fontFamily ? { fontFamily: it.fontFamily } : {}),
    ...(it.fontWeight ? { fontWeight: it.fontWeight } : {}), ...(it.fontStyle ? { fontStyle: it.fontStyle } : {}),
    ...(it.upper != null ? { upper: it.upper } : {}), ...(it.k ? { k: it.k } : {}), ...(it.tshadow ? { tshadow: it.tshadow } : {}) };
  const text = s.upper ? it.text.toUpperCase() : it.text;
  const base = it.size || s.size;
  const size = it.noFit ? base : Math.min(base, (width * (it.maxW || 0.88)) / Math.max(1, (text.length + (it.icon ? 1.6 : 0)) * s.k));
  const e = useEnter(it.appear ?? 0, it.anim);
  const fnow = useCurrentFrame(); const { fps: fpsT } = useVideoConfig();
  const strikeP = it.strike ? Math.max(0, Math.min(1, (fnow / fpsT - it.strike.at) / (it.strike.draw || 0.3))) : 0;
  if (it.img) return (
    <div style={{ opacity: e.opacity, transform: `rotate(${it.rotate || 0}deg) ${e.transform}`, marginTop: it.gap || 0, display: "flex", justifyContent: "center" }}>
      <Img src={staticFile(it.img)} style={{ height: it.imgH || 200, filter: "drop-shadow(0 6px 14px rgba(20,12,6,0.5))" }} />
    </div>);
  const body = it.spans ? it.spans.map((sp, i) => <span key={i} style={sp.color ? { color: sp.color } : undefined}>{s.upper ? sp.text.toUpperCase() : sp.text}</span>) : text;
  return (
    <div style={{ fontFamily: s.fontFamily, fontWeight: s.fontWeight, fontStyle: s.fontStyle || "normal",
      fontSize: size, lineHeight: it.lineHeight || 0.98, color: it.color || s.color, textShadow: it.shadow === false ? "none" : (s.tshadow || SHADOW),
      letterSpacing: it.tracking ?? (s.upper ? 1 : 0), whiteSpace: "nowrap", opacity: e.opacity,
      transform: `translate(${it.dx || 0}px, ${it.dy || 0}px) rotate(${it.rotate || 0}deg) ${e.transform}`,
      transformOrigin: "center", marginTop: it.gap || 0, display: "flex", alignItems: "center", justifyContent: it.justify || "center", gap: size * 0.28 }}>
      {it.icon && <Img src={staticFile(it.icon)} style={{ height: size * 0.82, width: size * 0.82, flex: "none", filter: "drop-shadow(0 2px 6px rgba(30,20,10,0.6))" }} />}
      <span style={{ position: "relative", display: "inline-block" }}>{body}
        {it.strike && strikeP > 0 && <span style={{ position: "absolute", left: "-3%", top: "50%", height: Math.max(4, size * 0.07), width: `${106 * strikeP}%`,
          background: it.strike.color || "#EBA39A", borderRadius: 99, transform: "translateY(-50%) rotate(-2deg)", boxShadow: "0 2px 6px rgba(30,20,10,0.4)" }} />}
      </span></div>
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

const Photo = ({ d }) => {   // reference photo card under the captions: fixed height, rounded, soft shadow, quick fade in/out
  const { width, height, fps } = useVideoConfig(); const frame = useCurrentFrame(); const t = frame / fps;
  const a = Math.max(0, Math.min(1, (t - d.appear) / 0.14)), o = Math.max(0, Math.min(1, (d.end - t) / 0.12));
  return <Img src={staticFile(d.src)} style={{ position: "absolute", left: d.x * width, top: d.y * height, height: d.h * height, width: d.w != null ? d.w * width : "auto", objectPosition: d.pos || "50% 50%",
    transform: `translateX(-50%) translateY(${(1 - a) * 18}px) scale(${0.94 + 0.06 * a})`, opacity: Math.min(a, o), borderRadius: d.radius ?? 22,
    border: "3px solid rgba(251,245,232,0.92)", boxShadow: "0 10px 28px rgba(20,12,6,0.55)", objectFit: "cover" }} />;
};

const Scrap = ({ d }) => {   // pop-up comment / photo card: centred at (x,y), tilted, springs in, quick exit; optional slow in-frame zoom (kb) and gold glow
  const { width, height, fps } = useVideoConfig(); const frame = useCurrentFrame(); const t = frame / fps;
  const fr = frame - Math.round(d.appear * fps); const sp = spring({ frame: fr, fps, config: { damping: 11, stiffness: 260, mass: 0.55 } });
  const o = Math.max(0, Math.min(1, (d.end - t) / (d.out ?? 0.1)));
  const kbS = d.kb ? 1 + (d.kb - 1) * Math.max(0, Math.min(1, (t - d.appear) / Math.max(0.01, d.end - d.appear))) : 1;
  const glow = d.glow ? `0 0 0 ${d.glowW ?? 7}px ${d.glow}, 0 0 46px 10px ${d.glow}88, ` : "";
  return (
    <div style={{ position: "absolute", left: d.x * width, top: d.y * height, width: d.w * width, overflow: "hidden", borderRadius: d.radius ?? 22,
      transform: `translate(-50%,-50%) rotate(${d.rot || 0}deg) scale(${(0.5 + 0.5 * sp) * (0.9 + 0.1 * o)})`, opacity: Math.min(1, fr / 2 + 0.2) * o,
      boxShadow: `${glow}0 12px 30px rgba(20,12,6,0.55)`, ...(d.aspect ? { aspectRatio: String(d.aspect) } : {}) }}>
      <Img src={staticFile(d.src)} style={{ width: "100%", height: d.aspect ? "100%" : "auto", objectFit: "cover", objectPosition: d.pos || "50% 50%", display: "block",
        transform: `scale(${kbS})`, transformOrigin: d.kbOrigin || "50% 35%" }} />
    </div>);
};


// ---------- floating explainer visuals (no box): ivory serif labels like the captions, frosted-glass chips, floating photo tiles ----------
const IVORY_ = "#FBF5E8", GREEN_ = "#5FAE78", REDX_ = "#E0705F", GOLD_ = "#E6CB86";
const TSH = "0 2px 8px rgba(30,20,10,0.9), 0 0 3px rgba(30,20,10,0.8), 0 0 20px rgba(30,20,10,0.55)";
const clamp01 = (v) => Math.max(0, Math.min(1, v));
const useFloatIn = (d) => {
  const { fps } = useVideoConfig(); const frame = useCurrentFrame(); const t = frame / fps;
  const o = clamp01((d.end - t) / 0.18), i = clamp01((t - d.appear) / 0.2);
  return { t, style: { opacity: Math.min(i, o), transform: `translate(-50%,0) translateY(${(1 - i) * 16}px)` } };
};
const popAt = (t, at, dur = 0.24) => { const p = clamp01((t - at) / dur); const e = 1 - Math.pow(1 - p, 3); return { opacity: p > 0 ? Math.min(1, p * 2.4) : 0, transform: `translateY(${(1 - e) * 14}px) scale(${0.82 + 0.18 * e})` }; };
const MChip = ({ text, t, at, tone = "glass", size = 30 }) => {
  const c = tone === "green" ? { bg: "rgba(76,158,104,0.92)", fg: "#FFFFFF", bd: "rgba(190,240,205,0.65)", sh: "0 6px 18px rgba(30,90,50,0.45)" }
          : tone === "gray" ? { bg: "rgba(24,18,14,0.38)", fg: "rgba(251,245,232,0.55)", bd: "rgba(251,245,232,0.18)", sh: "none" }
          : { bg: "rgba(24,18,14,0.52)", fg: IVORY_, bd: "rgba(251,245,232,0.38)", sh: "0 6px 18px rgba(10,6,4,0.35)" };
  return <span style={{ display: "inline-block", margin: `${size * 0.2}px ${size * 0.22}px`, padding: `${size * 0.3}px ${size * 0.66}px`, borderRadius: 999, background: c.bg, color: c.fg,
    border: `1.5px solid ${c.bd}`, boxShadow: c.sh, backdropFilter: "blur(12px)", WebkitBackdropFilter: "blur(12px)",
    fontFamily: "Inter", fontWeight: 600, fontSize: size, lineHeight: 1.12, letterSpacing: 0.2, whiteSpace: "nowrap", ...popAt(t, at) }}>{text}</span>;
};
const StageHead = ({ stage, label, t, at }) => {
  const p = clamp01((t - at) / 0.22);
  return (
    <div style={{ display: "flex", flexDirection: "column", alignItems: "center", marginBottom: 8 }}>
      <div style={{ fontFamily: "Instrument Serif", fontStyle: "italic", fontSize: 58, lineHeight: 1, color: IVORY_, textShadow: TSH, opacity: p, transform: `translateY(${(1 - p) * 8}px)` }}>{label}</div>
      <div style={{ display: "flex", gap: 8, marginTop: 10 }}>
        {[1, 2, 3].map((k) => <span key={k} style={{ width: k === stage ? 46 : 18, height: 5, borderRadius: 9, background: k <= stage ? GOLD_ : "rgba(251,245,232,0.4)", boxShadow: "0 1px 4px rgba(0,0,0,0.4)" }} />)}
      </div>
    </div>);
};
const MealFlow = ({ d }) => {   // 3 stages: meals you request -> groceries -> your meals (requested in gray + extra meals in green)
  const { width, height } = useVideoConfig(); const { t, style } = useFloatIn(d);
  const stage = t >= d.s3 ? 3 : t >= d.s2 ? 2 : 1; const st = stage === 3 ? d.s3 : stage === 2 ? d.s2 : d.s1;
  const label = ["Meals you request", "Groceries", "Your meals"][stage - 1];
  return (
    <div style={{ position: "absolute", left: d.x * width, top: d.y * height, width: d.w * width, display: "flex", flexDirection: "column", alignItems: "center", ...style }}>
      <StageHead stage={stage} label={label} t={t} at={stage === 1 ? d.appear : st} />
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center" }}>
        {stage === 1 && d.meals.map((m, i) => <MChip key={m} text={m} t={t} at={d.s1 + i * 0.14} size={42} />)}
        {stage === 2 && d.groceries.map((m, i) => <MChip key={m} text={m} t={t} at={d.s2 + i * 0.07} size={37} />)}
        {stage === 3 && <>
          <div style={{ width: "100%", textAlign: "center", fontFamily: "Inter", fontWeight: 500, fontSize: 31, whiteSpace: "nowrap", color: "rgba(251,245,232,0.72)", textShadow: TSH, margin: "4px 0 2px", ...popAt(t, d.s3) }}>{d.meals.join("  ·  ")}</div>
          <div style={{ width: "100%", textAlign: "center", fontFamily: "Inter", fontWeight: 300, fontSize: 56, color: IVORY_, textShadow: TSH, lineHeight: 0.9, ...popAt(t, d.s4) }}>+</div>
          <div style={{ width: "100%", textAlign: "center" }}>{d.extra.map((m, i) => <MChip key={m} text={m} t={t} at={d.s4 + 0.12 + i * 0.16} tone="green" size={38} />)}</div>
        </>}
      </div>
    </div>);
};
const SwapCard = ({ d }) => {   // dish, then cream (crossed out) -> greek yogurt; floating tiles, serif labels
  const { width, height } = useVideoConfig(); const { t, style } = useFloatIn(d);
  const tile = d.tile * width;
  const Tile = ({ src, label, at, strikeAt, glow }) => {
    const p = popAt(t, at); const sk = strikeAt != null ? clamp01((t - strikeAt) / 0.3) : 0;
    return (
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", width: tile + 20, ...p }}>
        <div style={{ width: tile, height: tile, borderRadius: 26, overflow: "hidden", background: "#fff", position: "relative", border: "3px solid rgba(251,245,232,0.92)",
          boxShadow: glow ? `0 0 0 3px ${GREEN_}, 0 0 28px 4px rgba(95,174,120,0.55), 0 10px 24px rgba(10,6,4,0.45)` : "0 10px 24px rgba(10,6,4,0.45)" }}>
          <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: `saturate(${1 - 0.5 * sk})`, opacity: 1 - 0.3 * sk }} />
          {strikeAt != null && <svg width={tile} height={tile} style={{ position: "absolute", left: 0, top: 0 }}>
            <line x1={tile * 0.14} y1={tile * 0.86} x2={tile * 0.14 + tile * 0.72 * sk} y2={tile * 0.86 - tile * 0.72 * sk} stroke={REDX_} strokeWidth={8} strokeLinecap="round" /></svg>}
        </div>
        <div style={{ position: "relative", marginTop: 12, fontFamily: "Instrument Serif", fontSize: 42, lineHeight: 0.95, textAlign: "center", color: strikeAt != null ? "rgba(251,245,232,0.7)" : IVORY_, textShadow: TSH, maxWidth: tile + 20 }}>
          {label}
          {strikeAt != null && <div style={{ position: "absolute", left: -4, top: "52%", height: 3, borderRadius: 3, background: REDX_, width: `calc(${sk * 100}% + 8px)`, boxShadow: "0 1px 4px rgba(0,0,0,0.5)" }} />}
        </div>
      </div>);
  };
  const ar = clamp01((t - d.t3) / 0.25);
  return (
    <div style={{ position: "absolute", left: d.x * width, top: d.y * height, width: d.w * width, display: "flex", alignItems: "flex-start", justifyContent: "center", gap: 10, ...style }}>
      <Tile src={d.dish} label={d.dishLabel} at={d.appear + 0.05} />
      {t >= d.t2 && <Tile src={d.from} label={d.fromLabel} at={d.t2} strikeAt={d.tStrike ?? d.t2 + 0.35} />}
      {t >= d.t2 && <svg width={64} height={tile} style={{ opacity: ar, transform: `translateX(${(1 - ar) * -16}px)`, filter: "drop-shadow(0 2px 4px rgba(0,0,0,0.6))", flexShrink: 0 }}>
        <path d={`M6 ${tile / 2} H52 M38 ${tile / 2 - 13} L54 ${tile / 2} L38 ${tile / 2 + 13}`} stroke={IVORY_} strokeWidth={5} fill="none" strokeLinecap="round" strokeLinejoin="round" /></svg>}
      {t >= d.t3 && <Tile src={d.to} label={d.toLabel} at={d.t3 + 0.1} glow />}
    </div>);
};

const DecorImg = ({ d }) => {
  const { width, height } = useVideoConfig(); const e = useEnter(d.appear || 0, d.anim || "pop");
  return <Img src={staticFile(d.src)} style={{ position: "absolute", left: d.x * width, top: d.y * height, width: d.w * width,
    transform: `translate(-50%,-50%) rotate(${d.rotate || 0}deg) ${e.transform}`, opacity: e.opacity }} />;
};


// ---------- episode graphics: counter, crowd of figures, single figure, full-screen card ----------
const Person = ({ x, y, h, color, opacity = 1 }) => (
  <g transform={`translate(${x} ${y})`} opacity={opacity}>
    <circle cx={0} cy={-h * 0.72} r={h * 0.17} fill={color} />
    <path d={`M ${-h * 0.27} 0 Q ${-h * 0.27} ${-h * 0.46} 0 ${-h * 0.48} Q ${h * 0.27} ${-h * 0.46} ${h * 0.27} 0 Z`} fill={color} />
  </g>
);
const Counter = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig();
  const p = Math.max(0, Math.min(1, (frame / fps - d.appear) / (d.dur || 1)));
  const v = Math.round(d.from + (d.to - d.from) * Easing.out(Easing.cubic)(p));
  const e = useEnter(d.appear, "fade");
  return <div style={{ position: "absolute", left: 0, right: 0, top: d.y * height, textAlign: "center", opacity: e.opacity * (d.opacity ?? 1),
    fontFamily: "Instrument Serif", fontSize: d.size, color: d.color, letterSpacing: 2, fontVariantNumeric: "tabular-nums",
    textShadow: "0 3px 14px rgba(30,20,10,0.7)" }}>{v.toLocaleString("en-US")}</div>;
};
const Crowd = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig(); const t = frame / fps;
  const cols = d.cols, rows = d.rows, x0 = d.x0 * width, y0 = d.y0 * height, w = d.w * width, hgt = d.h * height;
  const cw = w / cols, ch = hgt / rows, fh = Math.min(cw, ch) * 0.9;
  const ci = Math.floor(rows / 2) * cols + Math.floor(cols / 2);
  const col = (k) => { let s = (k + 1) * 9301 % 233280; return s / 233280; };
  const cp = Math.max(0, Math.min(1, (t - d.collapse) / 0.4));
  const bigP = spring({ frame: frame - Math.round(d.collapse * fps), fps, config: { damping: 13, stiffness: 180 } });
  const people = [];
  for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
    const k = r * cols + c; const delay = col(k) * (d.fill || 0.8);
    const a = Math.max(0, Math.min(1, (t - d.appear - delay) / 0.12));
    if (k === ci) continue;
    people.push(<Person key={k} x={x0 + c * cw + cw / 2} y={y0 + r * ch + ch * 0.95} h={fh} color="#FBF5E8" opacity={a * (1 - cp) * 0.9} />);
  }
  const cx = x0 + (ci % cols) * cw + cw / 2, cy = y0 + Math.floor(ci / cols) * ch + ch * 0.95;
  const scale = 1 + bigP * ((d.bigH || 260) / fh - 1);
  const tx = cx + (width / 2 - cx) * bigP, ty = cy + ((d.bigY || 0.42) * height - cy) * bigP;
  const appearC = Math.max(0, Math.min(1, (t - d.appear) / 0.12));
  const heart = t > d.collapse + 0.25 ? spring({ frame: frame - Math.round((d.collapse + 0.25) * fps), fps, config: { damping: 10 } }) : 0;
  return (
    <svg width={width} height={height} style={{ position: "absolute", left: 0, top: 0, filter: "drop-shadow(0 2px 4px rgba(30,20,10,0.55))" }}>
      {people}
      <g transform={`translate(${tx} ${ty}) scale(${scale})`}><Person x={0} y={0} h={fh} color={cp > 0 ? "#E6CB86" : "#FBF5E8"} opacity={appearC} /></g>
      {heart > 0 && <g transform={`translate(${tx + fh * scale * 0.42} ${ty - fh * scale * 1.0}) scale(${heart * fh * scale * 0.012})`}>
        <path d="M0 6 C-6 -2 -16 2 -12 10 C-9 16 0 22 0 22 C0 22 9 16 12 10 C16 2 6 -2 0 6 Z" fill="#EBA39A" /></g>}
    </svg>
  );
};
const Figure = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig();
  const sp = spring({ frame: frame - Math.round(d.appear * fps), fps, config: { damping: 12, stiffness: 220 } });
  if (frame / fps < d.appear) return null;
  return <svg width={width} height={height} style={{ position: "absolute", left: 0, top: 0, filter: "drop-shadow(0 2px 6px rgba(30,20,10,0.6))" }}>
    <g transform={`translate(${d.x * width} ${d.y * height}) scale(${sp})`}><Person x={0} y={0} h={d.h} color={d.color || "#E6CB86"} /></g></svg>;
};
const Card = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig(); const t = frame / fps;
  const fadeIn = Math.min(1, (t - d.appear) / (d.fade ?? 0.18)), fadeOut = d.fadeOut ? Math.min(1, (d.end - t) / d.fadeOut) : 1;
  const push = 1 + (d.push || 0) * Math.min(1, (t - d.appear) / Math.max(0.1, d.end - d.appear));
  const P = d.panel;                                      // overlay mode: a rounded panel over the centre of the footage
  const pop = P ? spring({ frame: frame - Math.round(d.appear * fps), fps, config: { damping: 14, stiffness: 200, mass: 0.7 } }) : 1;
  return (
    <AbsoluteFill style={{ opacity: Math.max(0, Math.min(fadeIn, fadeOut)), background: P ? "transparent" : (d.bg || "#2A211C") }}>
      {P && <div style={{ position: "absolute", left: P.x * width, top: P.y * height, width: P.w * width, height: P.h * height,
        background: d.bg || "rgba(42,33,28,0.93)", borderRadius: P.radius ?? 36, boxShadow: "0 18px 50px rgba(0,0,0,0.45)",
        transform: `scale(${0.85 + 0.15 * pop})`, transformOrigin: "center" }} />}
      <AbsoluteFill style={{ transform: `scale(${push * (P ? 0.85 + 0.15 * pop : 1)})`, display: "flex", flexDirection: "column", justifyContent: d.justify || "center",
        alignItems: d.align || "center", padding: `${d.padTop ?? 0}px ${d.padX ?? 80}px 0`, gap: d.rowGap ?? 26,
        ...(P ? { left: P.x * width, top: P.y * height, width: P.w * width, height: P.h * height, right: "auto", bottom: "auto", transformOrigin: "center" } : {}) }}>
        {(d.rows || []).filter((r) => t >= (r.appear ?? d.appear)).map((r, i) => r.img
          ? <DecorRowImg key={i} r={r} />
          : <div key={i} style={{ width: "100%" }}><Text it={{ style: "caps", noFit: !!r.noFit, ...r }} width={width} />
              {r.line && <div style={{ height: 3, background: r.lineColor || "rgba(230,203,134,0.55)", marginTop: 10,
                width: `${100 * Math.min(1, (t - (r.appear ?? 0)) / 0.35)}%` }} />}
              {r.sub && <div style={{ fontFamily: "Instrument Serif", fontSize: r.subSize || 46, color: r.subColor || "#D8C9B2", textAlign: r.justify === "flex-start" ? "left" : "center", marginTop: 6 }}>{r.sub}</div>}
            </div>)}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const DecorRowImg = ({ r }) => {
  const e = useEnter(r.appear ?? 0, r.anim || "pop");
  return <div style={{ display: "flex", justifyContent: "center", opacity: e.opacity, transform: e.transform }}>
    <Img src={staticFile(r.img)} style={{ height: r.h || 220, filter: "drop-shadow(0 4px 14px rgba(0,0,0,0.35))" }} /></div>;
};


// ---------- line drawing that draws itself on (paths in a 1000x1000 box) and swatch/price chips ----------
const DrawOn = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig(); const t = frame / fps;
  const p = Math.max(0, Math.min(1, (t - d.appear) / (d.draw || 0.8)));
  const out = d.fadeOut && t > d.end - d.fadeOut ? (d.end - t) / d.fadeOut : 1;
  const w = d.w * width;
  return <svg width={w} height={w} viewBox="0 0 1000 1000" style={{ position: "absolute", left: d.x * width - w / 2, top: d.y * height - w / 2,
    opacity: out, transform: `rotate(${d.rotate || 0}deg)`, filter: "drop-shadow(0 3px 8px rgba(30,20,10,0.6))", overflow: "visible" }}>
    {d.fill && <circle cx="500" cy="500" r={d.fill.r} fill={d.fill.color} opacity={Math.min(1, p * 2)} />}
    {d.paths.map((pd, i) => <path key={i} d={pd} fill="none" stroke={d.color || "#E6CB86"} strokeWidth={d.sw || 14} strokeLinecap="round"
      strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />)}
  </svg>;
};
const Chip = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig(); const t = frame / fps;
  const e = useEnter(d.appear, d.anim || "slideR");
  const out = d.fadeOut && t > d.end - d.fadeOut ? (d.end - t) / d.fadeOut : 1;
  const strikeP = d.strike ? Math.max(0, Math.min(1, (t - d.strike.at) / (d.strike.draw || 0.3))) : 0;
  return <div style={{ position: "absolute", left: d.x * width, top: d.y * height, width: d.w * width,
    transform: `translate(-50%,-50%) rotate(${d.rotate || 0}deg) ${e.transform}`, opacity: e.opacity * out,
    background: d.paper || "#FBF5E8", padding: d.pad ?? 14, paddingBottom: d.label ? 10 : (d.pad ?? 14), borderRadius: d.radius ?? 6,
    boxShadow: "0 10px 26px rgba(20,12,6,0.45)" }}>
    {d.color && <div style={{ height: d.h * height, background: d.color, borderRadius: 3 }} />}
    {d.img && <Img src={staticFile(d.img)} style={{ width: "100%", display: "block" }} />}
    {d.label && <div style={{ position: "relative", fontFamily: "Instrument Serif", fontStyle: d.italic === false ? "normal" : "italic",
      fontSize: d.labelSize || 40, color: d.ink || "#2A211C", textAlign: "center", marginTop: d.color || d.img ? 8 : 0, whiteSpace: "nowrap" }}>
      {d.label}
      {d.strike && strikeP > 0 && <span style={{ position: "absolute", left: "4%", top: "52%", height: 5, width: `${92 * strikeP}%`,
        background: d.strike.color || "#C2564B", borderRadius: 99, transform: "rotate(-4deg)" }} />}
    </div>}
  </div>;
};


// ---------- row of friends with hearts -> most hearts fade, a few go gold (likes vs. buyers) ----------
const Friends = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig(); const t = frame / fps;
  const n = d.n || 10, x0 = d.x0 * width, w = d.w * width, cw = w / n, fh = cw * 0.95, y = d.y * height;
  const heart = (cx, cy, s, fill, op) => <path transform={`translate(${cx} ${cy}) scale(${s})`} opacity={op}
    d="M0 6 C-6 -2 -16 2 -12 10 C-9 16 0 22 0 22 C0 22 9 16 12 10 C16 2 6 -2 0 6 Z" fill={fill} />;
  const out = [];
  for (let k = 0; k < n; k++) {
    const cx = x0 + k * cw + cw / 2;
    const a = Math.max(0, Math.min(1, (t - d.appear - k * 0.05) / 0.15));
    const keep = (d.keep || []).includes(k);
    const after = d.priceAt != null && t >= d.priceAt;
    const fade = after && !keep ? Math.max(0.25, 1 - (t - d.priceAt - k * 0.04) / 0.35) : 1;
    const ha = d.heartsAt != null ? Math.max(0, Math.min(1, (t - d.heartsAt - k * 0.06) / 0.15)) : 0;
    const hFade = after && !keep ? Math.max(0, 1 - (t - d.priceAt - k * 0.04) / 0.3) : 1;
    const col = after && keep ? "#E6CB86" : "#FBF5E8";
    out.push(<g key={k} opacity={a * fade}><Person x={cx} y={y} h={fh} color={col} /></g>);
    if (ha > 0) out.push(<g key={"h" + k}>{heart(cx + fh * 0.18, y - fh * 1.02, fh * 0.018 * (0.6 + 0.4 * ha), after && keep ? "#E6CB86" : "#EBA39A", ha * hFade)}</g>);
  }
  return <svg width={width} height={height} style={{ position: "absolute", left: 0, top: 0, filter: "drop-shadow(0 2px 5px rgba(20,12,6,0.6))" }}>{out}</svg>;
};

// ---------- mini landing page: product, price, early-access button with a click, sign-up counter ----------
const Landing = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig(); const t = frame / fps;
  const pop = spring({ frame: frame - Math.round(d.appear * fps), fps, config: { damping: 14, stiffness: 200 } });
  const out = d.fadeOut && t > d.end - d.fadeOut ? (d.end - t) / d.fadeOut : 1;
  const W = d.w * width, H = d.h * height;
  const vis = (at) => Math.max(0, Math.min(1, (t - at) / 0.25));
  const clickP = d.clickAt != null ? Math.max(0, Math.min(1, (t - d.clickAt + 0.5) / 0.5)) : 0;
  const pressed = d.clickAt != null && t >= d.clickAt && t < d.clickAt + 0.18;
  const cnt = d.countAt != null && t >= d.countAt ? Math.round(d.countTo * Easing.out(Easing.cubic)(Math.min(1, (t - d.countAt) / (d.countDur || 1.6)))) : 0;
  const serif = { fontFamily: "Instrument Serif", color: "#2A211C" };
  return (
    <div style={{ position: "absolute", left: d.x * width - W / 2, top: d.y * height - H / 2, width: W, height: H, opacity: out,
      transform: `scale(${0.85 + 0.15 * pop})`, background: "#FBF5E8", borderRadius: 30, boxShadow: "0 18px 50px rgba(0,0,0,0.45)",
      display: "flex", flexDirection: "column", alignItems: "center", padding: "26px 30px", gap: 14, overflow: "hidden" }}>
      <div style={{ width: "100%", display: "flex", justifyContent: "space-between", ...serif, fontSize: 34, letterSpacing: 4 }}>
        <span>YOUR BRAND</span><span style={{ opacity: 0.5 }}>≡</span></div>
      <div style={{ width: "100%", height: H * 0.34, background: "#EFE3CC", borderRadius: 18, display: "flex", alignItems: "center", justifyContent: "center", opacity: vis(d.productAt ?? d.appear) }}>
        <Img src={staticFile(d.productIcon)} style={{ height: "70%" }} /></div>
      <div style={{ ...serif, fontSize: 64, opacity: vis(d.priceAt ?? d.appear) }}>{d.price}</div>
      <div style={{ position: "relative", opacity: vis(d.buttonAt ?? d.appear), background: pressed ? "#B98A2E" : "#2A211C", color: "#FBF5E8",
        fontFamily: "Instrument Serif", fontSize: 40, letterSpacing: 3, padding: "16px 36px", borderRadius: 99, transform: `scale(${pressed ? 0.95 : 1})` }}>
        JOIN EARLY ACCESS
        {clickP > 0 && <Img src={staticFile(d.cursor)} style={{ position: "absolute", width: 70, left: `${70 + 40 * (1 - clickP)}%`, top: `${60 + 60 * (1 - clickP)}%` }} />}
      </div>
      <div style={{ ...serif, fontSize: 38, opacity: d.countAt != null && t >= d.countAt ? 1 : 0, fontVariantNumeric: "tabular-nums" }}>
        <span style={{ color: "#B98A2E" }}>{cnt}</span> signed up</div>
    </div>);
};


// ---------- credit roll: lines enter at the bottom, each new line pushes the stack up, lines fade out at the top ----------
const Roll = ({ d }) => {
  const frame = useCurrentFrame(); const { fps, width, height } = useVideoConfig(); const t = frame / fps;
  const ease = (x) => { const c = Math.max(0, Math.min(1, x)); return 1 - Math.pow(1 - c, 3); };
  const S = d.lines.reduce((a, l) => a + ease((t - l.at) / 0.28), 0);
  const out = d.fadeAt != null ? Math.max(0, Math.min(1, 1 - (t - d.fadeAt) / 0.25)) : 1;
  return (
    <AbsoluteFill style={{ opacity: out }}>
      {d.lines.map((l, k) => {
        const e = ease((t - l.at) / 0.28); if (e <= 0) return null;
        const y = d.bottomY - d.pitch * (S - (k + 1));
        const top = Math.max(0, Math.min(1, (y - d.topY) / d.pitch));
        const op = Math.min(e, top); if (op <= 0.01) return null;
        return <div key={k} style={{ position: "absolute", left: 0, right: 0, top: y * height, transform: "translateY(-50%)", textAlign: "center", opacity: op,
          fontFamily: "Instrument Serif", fontSize: d.size, color: d.color || "#FBF5E8", letterSpacing: 3, whiteSpace: "nowrap", lineHeight: 1,
          textShadow: "0 2px 8px rgba(30,20,10,0.9), 0 0 3px rgba(30,20,10,0.85), 0 0 18px rgba(30,20,10,0.65), 0 0 40px rgba(30,20,10,0.45)" }}>{l.text.toUpperCase()}</div>;
      })}
    </AbsoluteFill>
  );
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
    if (m.ox2 != null) ox = m.ox + (m.ox2 - m.ox) * e;   // pan: slide the scale origin (constant zoom => sideways camera move)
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
        <OffthreadVideo src={staticFile(base)} style={{ width: "100%", height: "100%" }} />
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
        d.type === "photo" ? <Photo key={`d${i}`} d={d} /> :
        d.type === "scrap" ? <Scrap key={`d${i}`} d={d} /> :
        d.type === "mealflow" ? <MealFlow key={`d${i}`} d={d} /> :
        d.type === "leftovers" ? <Leftovers key={`d${i}`} d={d} /> :
        d.type === "swap" ? <SwapCard key={`d${i}`} d={d} /> :
        d.type === "counter" ? <Counter key={`d${i}`} d={d} /> :
        d.type === "roll" ? <Roll key={`d${i}`} d={d} /> :
        d.type === "friends" ? <Friends key={`d${i}`} d={d} /> :
        d.type === "landing" ? <Landing key={`d${i}`} d={d} /> :
        d.type === "draw" ? <DrawOn key={`d${i}`} d={d} /> :
        d.type === "chip" ? <Chip key={`d${i}`} d={d} /> :
        d.type === "crowd" ? <Crowd key={`d${i}`} d={d} /> :
        d.type === "figure" ? <Figure key={`d${i}`} d={d} /> :
        d.type === "card" ? <Card key={`d${i}`} d={d} /> :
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
          {blk.items.filter((it) => t >= (it.show ?? it.appear ?? blk.start) && t < (it.until ?? blk.end)).map((it, i) => <Text key={i} it={it} width={width} />)}
        </div>)}

      {cap && (
        <div style={{ position: "absolute", left: 0, right: 0, top: `${cap.y * 100}%`, transform: "translateY(-50%)",
          display: "flex", justifyContent: "center", padding: "0 40px" }}>
          <Text it={{ ...cap, appear: cap.start, size: cap.fixed ? cap.size : (STYLE[cap.style] || STYLE.caps).size * (cap.scale || 1) }} width={width} />
        </div>)}

      {sfx.map((s, i) => (
        <Sequence key={`s${i}`} from={f(s.t, fps)} durationInFrames={Math.max(1, f(s.dur ?? 1.6, fps))}>
          <Audio src={staticFile(`sfx/${s.name}.wav`)} volume={s.volume ?? 0.25} />
        </Sequence>))}
    </AbsoluteFill>
  );
};
