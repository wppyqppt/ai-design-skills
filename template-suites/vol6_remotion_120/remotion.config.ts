import { Config } from '@remotion/cli/config';

Config.setVideoImageFormat('jpeg');
Config.setOverwriteOutput(true);
Config.setPixelFormat('yuv420p');
Config.setCodec('h264');
// Symlink ~/DesignAssets to ./public/DesignAssets for staticFile('DesignAssets/...') resolution
Config.setPublicDir('./public');
