import { Composition } from "remotion";
import { StyleTest } from "./StyleTest";
export const Root = () => (
  <Composition id="StyleTest" component={StyleTest} durationInFrames={60} fps={30} width={1080} height={1920} />
);
