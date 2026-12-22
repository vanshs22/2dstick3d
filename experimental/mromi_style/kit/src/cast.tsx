// Entry for drawing people only (studio.py cast): no film set, so none of its models, textures or skies have to be there.
import {Composition, registerRoot} from 'remotion';
import {CastDump} from './engine/check/CastDump';
registerRoot(() => <Composition id="CastDump" component={CastDump} durationInFrames={100000} fps={30} width={540} height={960} />);
