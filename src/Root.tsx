import React from 'react';
import {Composition} from 'remotion';
import {Marlin as MarlinV1} from './Marlin';
import {MarlinV2} from './v2/MarlinV2';
import {MarlinV3} from './v3/MarlinV3';
import {V3} from './v3/timeline';
import {MarlinV4} from './v4/MarlinV4';
import {MarlinV5} from './v5/MarlinV5';
import {MarlinV6} from './v6/MarlinV6';
import {V5} from './v5/timeline';
import {V4} from './v4/timeline';
import {ThreeSmokeTest} from './shots/ThreeSmokeTest';
import {VIDEO} from './theme';

const PHOTO_V62 = {shot01: 'seedance/shot01_photoreal.mp4', shot06: 'seedance/shot06_photoreal.mp4',
  shot06b: 'seedance/shot06b_photoreal.mp4', shotc1: 'seedance/shotc1_photoreal.mp4'};
// v6.3 adds 03 Task: the fan (shotf1) and the strut (shotk1). shot07 (the lift onto the foil) stays Blender: four Seedance
// rounds kept reproducing its previz spray (docs/v63-notes.md). shotk1 also appears later (04 Close, the finale); those cuts
// stay Blender until their section is converted.
const PHOTO_V63 = {...PHOTO_V62, shotf1: 'seedance/shotf1_photoreal.mp4', shotk1: 'seedance/shotk1_photoreal.mp4'};
// v6.4: the client's clay method (clay render for camera and motion, approved frames for the look): the lift (shot07) and 04 Close
// (the run shot09, head-on shotr2, top-down shott1; its strut and go-fast cuts reuse shotk1 and shot01). The finale's SPRINT cuts
// reuse these plates but stay Blender until the finale is converted.
const PHOTO_V64: Record<string, string> = {...PHOTO_V63, shot07: 'seedance/shot07_photoreal.mp4', shot09: 'seedance/shot09_photoreal.mp4',
  shotr2: 'seedance/shotr2_photoreal.mp4', shott1: 'seedance/shott1_photoreal.mp4'};
// v6.5: the rest (05 Shadow, 06 Stop, the finale). The thermal view (shot10_ir) is a photoreal white-hot thermal plate.
const PHOTO_V65: Record<string, string> = {...PHOTO_V64, shot10: 'seedance/shot10_photoreal.mp4', shot10h: 'seedance/shot10h_photoreal.mp4',
  shot10_ir: 'seedance/shot10_ir_photoreal.mp4', shoti1: 'seedance/shoti1_photoreal.mp4', shotz1: 'seedance/shotz1_photoreal.mp4'};

export const RemotionRoot: React.FC = () => (
  <>
    {/* Current cut: Animatic v6.5 = v6.0 with the approved Drill Instructor narration and every shot photoreal (Seedance 2.5:
        clay pass for camera and motion, the approved frame for the look), 24 fps */}
    <Composition id="Marlin" component={MarlinV6} durationInFrames={60 * V5.fps} {...V5}
      defaultProps={{slate: true, version: 'ANIMATIC v6.5', audio: 'audio/v61/mix.flac', photo: PHOTO_V65}} />
    {/* FINAL delivery (client, 30 Nov): v6.5 with no review markings (no slate: no version badge, section tag, timecode or
        "concept visualization · 3D previz · not final" line) and no internal placeholders on the end card */}
    <Composition id="MarlinFinal" component={MarlinV6} durationInFrames={60 * V5.fps} {...V5}
      defaultProps={{slate: false, final: true, version: '', audio: 'audio/v61/mix.flac', photo: PHOTO_V65}} />
    {/* Animatic v6.4: photoreal 0:00-0:29 */}
    <Composition id="MarlinV64" component={MarlinV6} durationInFrames={60 * V5.fps} {...V5}
      defaultProps={{slate: true, version: 'ANIMATIC v6.4', audio: 'audio/v61/mix.flac', photo: PHOTO_V64}} />
    {/* Animatic v6.3: photoreal 0:00-0:21 except the lift */}
    <Composition id="MarlinV63" component={MarlinV6} durationInFrames={60 * V5.fps} {...V5}
      defaultProps={{slate: true, version: 'ANIMATIC v6.3', audio: 'audio/v61/mix.flac', photo: PHOTO_V63}} />
    {/* Animatic v6.2: photoreal 0:00-0:14 */}
    <Composition id="MarlinV62" component={MarlinV6} durationInFrames={60 * V5.fps} {...V5}
      defaultProps={{slate: true, version: 'ANIMATIC v6.2', audio: 'audio/v61/mix.flac', photo: PHOTO_V62}} />
    {/* Animatic v6.1: the photoreal opening shot only (the v6.1 file was rendered before the narration was re-matched) */}
    <Composition id="MarlinV61" component={MarlinV6} durationInFrames={60 * V5.fps} {...V5}
      defaultProps={{slate: true, version: 'ANIMATIC v6.1', audio: 'audio/v61/mix.flac', photo: {shot01: 'seedance/shot01_photoreal.mp4'}}} />
    {/* Animatic v6.0 (client updates of 23 Nov on the v4.0 film: Sprint. Shadow. Stop.) */}
    <Composition id="MarlinV60" component={MarlinV6} durationInFrames={60 * V5.fps} {...V5} defaultProps={{slate: true}} />
    <Composition id="MarlinA" component={MarlinV5} durationInFrames={60 * V5.fps} {...V5}
      defaultProps={{slate: true, audio: 'audio/v5/mix.flac', version: 'ANIMATIC v5.1 · A'}} />
    <Composition id="MarlinB" component={MarlinV5} durationInFrames={60 * V5.fps} {...V5}
      defaultProps={{slate: true, audio: 'audio/v5/mix_deep.flac', version: 'ANIMATIC v5.2 · B'}} />
    <Composition id="MarlinV4" component={MarlinV4} durationInFrames={60 * V4.fps} {...V4} defaultProps={{slate: true}} />
    <Composition id="MarlinV3" component={MarlinV3} durationInFrames={60 * V3.fps} {...V3} defaultProps={{slate: true}} />
    <Composition id="MarlinV2" component={MarlinV2} durationInFrames={60 * VIDEO.fps} {...VIDEO} defaultProps={{slate: true}} />
    <Composition id="MarlinV1" component={MarlinV1} durationInFrames={60 * VIDEO.fps} {...VIDEO} />
    <Composition id="ThreeSmokeTest" component={ThreeSmokeTest} durationInFrames={90} {...VIDEO} />
  </>
);
