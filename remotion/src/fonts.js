// Load the style's look-alike fonts from ../assets/fonts (served as the public dir).
import { staticFile, delayRender, continueRender } from "remotion";
const FONTS = [
  ["Anton", "fonts/Anton-Regular.ttf", "400", "normal"],
  ["Oswald", "fonts/Oswald-Bold.ttf", "700", "normal"],
  ["Inter", "fonts/Inter-Bold.ttf", "700", "normal"],
  ["Fraunces", "fonts/Fraunces-Bold.ttf", "700", "normal"],
  ["Fraunces", "fonts/Fraunces-BoldItalic.ttf", "700", "italic"],
  ["Inter", "fonts/Inter-Black.ttf", "900", "normal"],
  ["Fraunces", "fonts/Fraunces-Black.ttf", "900", "normal"],
  ["Caveat", "fonts/Caveat-Bold.ttf", "700", "normal"],
  ["Instrument Serif", "fonts/InstrumentSerif-Regular.ttf", "400", "normal"],
  ["Instrument Serif", "fonts/InstrumentSerif-Italic.ttf", "400", "italic"],
  ["TikTok Sans", "fonts/TikTokSans-VF.woff2", "300 900", "normal"],
  ["Josefin Sans", "fonts/JosefinSans-VF.woff2", "100 700", "normal"],
];
if (typeof document !== "undefined") {
  const handle = delayRender("loading fonts");
  Promise.all(FONTS.map(([family, file, weight, style]) => {
    const f = new FontFace(family, `url(${staticFile(file)})`, { weight, style });
    document.fonts.add(f);
    return f.load();
  })).then(() => continueRender(handle)).catch((e) => { console.error(e); continueRender(handle); });
}
