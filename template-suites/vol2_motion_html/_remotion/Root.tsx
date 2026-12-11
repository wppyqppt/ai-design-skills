import React from 'react';
import { Composition } from 'remotion';
import { HtmlMotionBridge } from './HtmlMotionBridge';
import { MOTION_REGISTRY } from './remotion_registry';

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {MOTION_REGISTRY.map((item) => (
        <Composition
          key={item.id}
          id={item.id}
          component={HtmlMotionBridge}
          durationInFrames={item.durationInFrames}
          fps={item.fps}
          width={item.width}
          height={item.height}
          defaultProps={{ htmlPath: item.htmlPath }}
        />
      ))}
    </>
  );
};
