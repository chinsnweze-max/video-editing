// Assets (fonts, graphics, sfx) live in ../assets and are served via staticFile().
import { Config } from "@remotion/cli/config";
Config.setPublicDir("../assets");
Config.setVideoImageFormat("jpeg");
