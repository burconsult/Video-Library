import React from 'react';
import {
  AbsoluteFill, Composition, Easing, interpolate, registerRoot,
  useCurrentFrame, useVideoConfig,
} from 'remotion';

type TitleProps = {title: string; label: string; accent: string};
const defaults: TitleProps = {title: 'Sound', label: 'Signal studies', accent: '#EFF860'};

// No remote assets. Size the type for the permitted title length and proof longer translations.
const Signal = ({title, label, accent}: TitleProps) => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames, width, height} = useVideoConfig();
  const t = frame / fps;
  const ease = {extrapolateLeft:'clamp', extrapolateRight:'clamp', easing:Easing.out(Easing.cubic)} as const;
  const intro = interpolate(t, [0, 0.72], [0, 1], ease);
  const amount = interpolate(frame, [0, durationInFrames - 1], [0.14, 0.97], ease);
  const weight = (index: number) => {
    const d = index / 43;
    const envelope = Math.exp(-((d - amount) ** 2) * 13);
    return 10 + 248 * (0.17 + envelope) * (0.6 + 0.4 * Math.cos(index * 0.84 - t * 4.1));
  };
  const ink = '#102F32';
  return <AbsoluteFill style={{backgroundColor:ink, color:'#FFFAED', fontFamily:'Arial, sans-serif'}}>
    <svg width={width} height={height} viewBox="0 0 960 540" style={{position:'absolute'}}>
      <path d="M50 92H910M50 439H910" stroke="#7F9891" strokeWidth="1.3"/>
      <circle cx="62" cy="58" r="10" fill={accent}/>
      {Array.from({length:44},(_,i)=>{
        const x = 554 + i * 8.2;
        const height = weight(i) * (0.3 + intro * 0.7);
        return <path key={i} d={`M${x} ${266-height/2}v${height}`}
           stroke={accent} strokeWidth="5.4" strokeLinecap="round"/>;
      })}
      <path d={`M50 440h${860 * frame / (durationInFrames-1)}`} stroke={accent} strokeWidth="4"/>
    </svg>
    <div style={{position:'absolute', top:47, left:88, fontWeight:700, letterSpacing:2.7, fontSize:19, textTransform:'uppercase'}}>{label}</div>
    <div style={{position:'absolute', top:46, right:50, fontSize:20}}>01 / 03</div>
    <div style={{position:'absolute', top:197, left:46, color:'#FFFAED', fontWeight:700, letterSpacing:'-0.065em',
      fontSize:Math.min(144, 780 / Math.max(title.length,1)), lineHeight:1, maxWidth:484, whiteSpace:'nowrap',
      opacity:intro, transform:`translateY(${(1-intro)*50}px)`}}>{title}</div>
    <div style={{position:'absolute', top:472, left:50, fontWeight:700, fontSize:21}}>Video Library</div>
    <div style={{position:'absolute', top:473, right:50, fontFamily:'monospace', fontSize:17, color:accent}}>
      {String(frame).padStart(3,'0')} / {String(durationInFrames-1).padStart(3,'0')}
    </div>
  </AbsoluteFill>;
};

const Root = () => <Composition id="Signal" component={Signal} width={960} height={540}
    fps={30} durationInFrames={120} defaultProps={defaults}/>;
registerRoot(Root);
