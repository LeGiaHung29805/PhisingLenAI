/** Decorative illustration shared by sign-in and the empty assessment panel. */
export function ShieldArt() {
  return <svg className="art" viewBox="0 0 320 210" aria-hidden="true" fill="none">
    <defs>
      <linearGradient id="glass" x1=".2" y1="0" x2=".8" y2="1">
        <stop stopColor="#fff"/><stop offset="1" stopColor="#f3f2ff"/>
      </linearGradient>
      <linearGradient id="violet" x1="0" x2=".9" y1=".1" y2=".9">
        <stop stopColor="#9d92ff"/><stop offset=".55" stopColor="#6c5af0"/><stop offset="1" stopColor="#392ac0"/>
      </linearGradient>
      <linearGradient id="shine" x1="0" x2="1" y1="0" y2=".8">
        <stop stopColor="white" stopOpacity=".45"/><stop offset="1" stopColor="white" stopOpacity="0"/>
      </linearGradient>
      <filter id="shade" x="-50%" y="-50%" width="200%" height="230%">
        <feDropShadow dx="0" dy="10" stdDeviation="8" floodColor="#5145b7" floodOpacity=".18"/>
      </filter>
    </defs>
    <circle cx="156" cy="108" r="94" fill="#e9e6ff"/>
    <circle cx="156" cy="108" r="80" stroke="#fff" strokeWidth="1.4" strokeDasharray="3 5"/>
    <ellipse cx="158" cy="109" rx="145" ry="46" transform="rotate(-19 158 109)" stroke="#d4cfff" strokeWidth="1.6"/>
    <g transform="rotate(-8 134 99)" filter="url(#shade)">
      <rect x="64" y="47" width="166" height="112" rx="14" fill="url(#glass)" stroke="#cdc6ff" strokeWidth="2"/>
      <path d="M65 73h164" stroke="#dedafa" strokeWidth="2"/>
      {[80,90,100].map(x => <circle key={x} cx={x} cy="60" r="3" fill="#ae9efa"/>)}
      <rect x="80" y="86" width="133" height="28" rx="7" fill="#ebe9ff"/>
      <g stroke="#8371e9" strokeWidth="2.6" strokeLinecap="round">
        <path d="m95 99 3-3a5 5 0 1 1 7 7l-2 2m-3-4-4 4a5 5 0 0 1-7-7l2-2"/>
        <path d="M120 100h58" stroke="#c1b8fe" strokeWidth="5"/>
      </g>
      <path d="M82 127h64m-64 13h38" stroke="#dedaf9" strokeWidth="6" strokeLinecap="round"/>
    </g>
    <g transform="rotate(8 213 134)" filter="url(#shade)">
      <path d="m211 73 48 18v31c0 34-24 57-48 68-24-11-48-34-48-68V91Z" fill="url(#violet)" stroke="#fff" strokeWidth="4" strokeLinejoin="round"/>
      <path d="m211 84 39 14v24c0 28-19 47-39 57-20-10-39-29-39-57V98Z" fill="url(#shine)" stroke="#fff" strokeOpacity=".36" strokeWidth="1.6"/>
      <path d="m191 128 13 13 28-30" stroke="white" strokeWidth="9" strokeLinecap="round" strokeLinejoin="round"/>
    </g>
    <g strokeWidth="3.5" strokeLinecap="round">
      <path d="M37 75h12m-6-6v12m227 59h14m-7-7v14" stroke="#8271e6"/>
      <path d="M244 28h10m-5-5v10M89 176h10m-5-5v10" stroke="#34b7ad"/>
    </g>
    <circle cx="283" cy="74" r="4.5" fill="#9c8df4"/><circle cx="41" cy="148" r="5" fill="#37b9ad"/>
  </svg>
}
