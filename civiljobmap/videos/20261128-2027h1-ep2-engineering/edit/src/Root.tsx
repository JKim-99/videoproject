import React from "react";
import {Composition} from "remotion";
import {MyComposition, INTRO_SEC} from "./Composition";
import data from "../public/data.json";

export const RemotionRoot: React.FC = () => (
  <Composition id="Main" component={MyComposition} durationInFrames={Math.ceil((data.total + INTRO_SEC) * data.fps) + 15} fps={data.fps} width={1080} height={1920} />
);
