/**
 * R13 | @remotion/three 3D 确定性渲染桥接组件
 * Deterministic ThreeCanvas wrapper with studio 3-point lighting & procedural environment.
 */
import React from 'react';
import { ThreeCanvas } from '@remotion/three';
import { useVideoConfig } from 'remotion';

export const ThreeBridge: React.FC<{
  cameraPosition?: [number, number, number];
  fov?: number;
  children: React.ReactNode;
}> = ({ cameraPosition = [0, 0, 5.5], fov = 40, children }) => {
  const { width, height } = useVideoConfig();

  return (
    <ThreeCanvas
      width={width}
      height={height}
      camera={{ position: cameraPosition, fov }}
      style={{ width: '100%', height: '100%' }}
    >
      {/* Procedural 3-point studio lighting */}
      <ambientLight intensity={0.45} />
      <directionalLight position={[5, 6, 5]} intensity={1.4} color="#FFFFFF" />
      <directionalLight position={[-6, -2, 3]} intensity={0.65} color="#60A5FA" />
      <pointLight position={[0, 4, -4]} intensity={0.9} color="#C084FC" />
      {children}
    </ThreeCanvas>
  );
};
