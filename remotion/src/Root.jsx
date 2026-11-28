import { Composition, staticFile } from "remotion";
import { StyleTest } from "./StyleTest";
import { TalkingEdit } from "./TalkingEdit";

// TalkingEdit reads its props from a JSON file: --props=path/to/edit.json
// ({ durationInFrames, base, captions, title, tiles, inserts, callouts, sfx }).
export const Root = () => (
  <>
    <Composition id="StyleTest" component={StyleTest} durationInFrames={60} fps={30} width={1080} height={1920} />
    <Composition id="TalkingEdit" component={TalkingEdit} fps={30} width={1080} height={1920}
      durationInFrames={30} defaultProps={{ base: "media/base.mp4" }}
      calculateMetadata={({ props }) => ({ durationInFrames: props.durationInFrames || 30 })} />
  </>
);
