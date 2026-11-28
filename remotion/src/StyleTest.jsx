// Visual test of the look-alike fonts + graphics + SFX in the B-leaning style.
import { AbsoluteFill, Img, Audio, Sequence, staticFile, useCurrentFrame, interpolate, spring, useVideoConfig } from "remotion";
import "./fonts";

const shadow = "0 4px 10px rgba(0,0,0,0.45)";
const words = [
  { t: 0, text: "I'VE", font: "Anton", color: "#FFFFFF", size: 190 },
  { t: 10, text: "gained", font: "Oswald", color: "#FFFFFF", size: 170, upper: true },
  { t: 20, text: "1,000", font: "Fraunces", color: "#F8D4F0", size: 180, italic: true },
  { t: 32, text: "followers", font: "Fraunces", color: "#E8C77A", size: 170 },
  { t: 46, text: "so", font: "Inter", color: "#F6C1DC", size: 190 },
];

const Caption = ({ w }) => (
  <div style={{ position: "absolute", top: "64%", width: "100%", textAlign: "center", transform: "translateY(-50%)",
    fontFamily: w.font, fontStyle: w.italic ? "italic" : "normal", fontWeight: w.font === "Anton" || w.font === "Instrument Serif" ? 400 : 700,
    fontSize: w.size, color: w.color, textShadow: shadow, textTransform: w.upper ? "uppercase" : "none", lineHeight: 1 }}>
    {w.text}
  </div>
);

export const StyleTest = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: frame - 30, fps, config: { damping: 12 } });
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#6b5a73, #3c3442)" }}>
      {/* title, Instrument Serif italic + sparkles + camera sticker */}
      <div style={{ position: "absolute", top: 110, left: 70, fontFamily: "Instrument Serif", fontStyle: "italic",
        fontSize: 150, color: "#F6C1DC", textShadow: shadow }}>the final cut</div>
      <div style={{ position: "absolute", top: 270, left: 90, fontFamily: "Inter", fontWeight: 700, fontSize: 52, color: "#FFF" }}>
        ep.1 – beginners guide</div>
      <Img src={staticFile("graphics/sparkle_cluster.png")} style={{ position: "absolute", top: 60, left: 20, width: 110,
        opacity: interpolate(frame % 30, [0, 15, 30], [0.6, 1, 0.6]) }} />
      <Img src={staticFile("graphics/camera_sticker.png")} style={{ position: "absolute", top: 230, left: 720, width: 200 }} />
      {/* overlay card popping in with an arrow */}
      <div style={{ position: "absolute", top: 520, left: 140, width: 800, height: 360, borderRadius: 36, background: "#1c1c1e",
        transform: `scale(${pop})`, boxShadow: "0 12px 30px rgba(0,0,0,.4)" }} />
      <Img src={staticFile("graphics/arrow_curve_down.png")} style={{ position: "absolute", top: 760, left: 560, width: 380,
        opacity: frame > 36 ? 1 : 0 }} />
      {words.map((w, i) => {
        const end = words[i + 1]?.t ?? 60;
        return frame >= w.t && frame < end ? <Caption key={i} w={w} /> : null;
      })}
      <Sequence from={30}><Audio src={staticFile("sfx/pop.wav")} volume={0.5} /></Sequence>
      <Sequence from={36}><Audio src={staticFile("sfx/swipe.wav")} volume={0.4} /></Sequence>
    </AbsoluteFill>
  );
};
