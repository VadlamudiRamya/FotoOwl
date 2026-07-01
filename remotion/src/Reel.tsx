import React from "react";
import { AbsoluteFill, Sequence, Img, staticFile, useCurrentFrame, useVideoConfig, interpolate } from "remotion";

const Scene: React.FC<{ image: string; caption?: string; kenBurns: "in" | "out" | "none" }> = ({ image, caption, kenBurns }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const scale =
    kenBurns === "in"
      ? interpolate(frame, [0, durationInFrames], [1, 1.08], { extrapolateRight: "clamp" })
      : kenBurns === "out"
      ? interpolate(frame, [0, durationInFrames], [1.08, 1], { extrapolateRight: "clamp" })
      : 1;
  const opacity = interpolate(frame, [0, 15], [0, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ opacity }}>
      <Img src={staticFile(image)} style={{ width: "100%", height: "100%", objectFit: "cover", transform: `scale(${scale})` }} />
      {caption && (
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 100 }}>
          <div style={{ color: "white", fontSize: 40, fontFamily: "Georgia, serif" }}>{caption}</div>
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

export const Reel: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "black" }}>
    <Sequence from={0} durationInFrames={135}><Scene image="couple_smiling.jpg" caption="it began here" kenBurns="in" /></Sequence>
    <Sequence from={135} durationInFrames={120}><Scene image="rings_closeup.jpg" kenBurns="in" /></Sequence>
    <Sequence from={255} durationInFrames={150}><Scene image="first_dance.jpg" caption="every step, together" kenBurns="out" /></Sequence>
    <Sequence from={405} durationInFrames={135}><Scene image="cake_cutting.jpg" caption="sweetness shared" kenBurns="in" /></Sequence>
    <Sequence from={540} durationInFrames={180}><Scene image="sunset_exit.jpg" caption="forever starts now" kenBurns="out" /></Sequence>
  </AbsoluteFill>
);
