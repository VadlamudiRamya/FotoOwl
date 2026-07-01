import { registerRoot, Composition } from "remotion";
import { Reel } from "./Reel";

// Total duration is computed from the storyboard at runtime via the composition,
// but we default to 600 frames (20s @ 30fps) here as a safe upper bound.
export const ReelRoot = () => (
  <Composition
    id="Reel"
    component={Reel}
    durationInFrames={600}
    fps={30}
    width={1080}
    height={1920}
  />
);

registerRoot(ReelRoot);
