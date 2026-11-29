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

export const RemotionRoot: React.FC = () => (
  <>
    {/* Current cut: Animatic v6.1 = v6.0 with the Drill Instructor narrator and a photoreal opening shot (Seedance 2.5), 24 fps */}
    <Composition id="Marlin" component={MarlinV6} durationInFrames={60 * V5.fps} {...V5}
      defaultProps={{slate: true, version: 'ANIMATIC v6.1', audio: 'audio/v61/mix.flac', opening: 'seedance/shot01_photoreal.mp4'}} />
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
