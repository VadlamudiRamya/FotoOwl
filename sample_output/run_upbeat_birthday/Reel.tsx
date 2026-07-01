import React from "react";
import { AbsoluteFill, Sequence, Img, staticFile, useCurrentFrame, interpolate } from "remotion";

const Scene: React.FC<{ image: string; caption: string }> = ({ image, caption }) => {
  const frame = useCurrentFrame();
  const scale = interpolate(frame, [0, 10], [1.3, 1], { extrapolateRight: "clamp" });
  const captionScale = interpolate(frame, [0, 8], [0.5, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill>
      <Img src={staticFile(image)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${scale})` }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ color: "#FFD400", fontSize: 64, fontWeight: 900, fontFamily: "Arial Black, sans-serif", transform: `scale(${captionScale})`, textShadow: "4px 4px 0 black" }}>
          {caption}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <Sequence from={0} durationInFrames={36}><Scene image="couple_smiling.jpg" caption="THE PARTY STARTS" /></Sequence>
    <Sequence from={36} durationInFrames={45}><Scene image="toast_speech.jpg" caption="CHEERS!" /></Sequence>
    <Sequence from={81} durationInFrames={39}><Scene image="cake_cutting.jpg" caption="CUT IT UP" /></Sequence>
    <Sequence from={120} durationInFrames={45}><Scene image="guests_laughing.jpg" caption="ENERGY!" /></Sequence>
    <Sequence from={165} durationInFrames={39}><Scene image="first_dance.jpg" caption="ON THE FLOOR" /></Sequence>
    <Sequence from={204} durationInFrames={36}><Scene image="sunset_exit.jpg" caption="UNTIL NEXT TIME" /></Sequence>
  </AbsoluteFill>
);
