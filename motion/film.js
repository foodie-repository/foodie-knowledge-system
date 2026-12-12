/* Coordinates use a 1600 × 900 composition. All movement is evaluated from time. */
function createFilm(canvas, story, timing) {
  const g = canvas.getContext('2d', {alpha:false});
  const ink = '#101e39', milk = '#fbf6e9', blue = '#224ce6', gold = '#ffbe36';
  const coral = '#ff6544', aqua = '#77deca', white = '#fffef9', pale = '#ccdeff';
  const tau = Math.PI * 2, sin = Math.sin, cos = Math.cos;
  const clamp = n => Math.min(1, Math.max(0, n));
  const mix = (a,b,t) => a + (b-a)*t;
  const ease = gsap.parseEase('power2.inOut');
  const phase = (t,at,d=1) => ease(clamp((t-at)/d));
  const tl = gsap.timeline({paused:true});
  const last = timing.at(-1).at(-1);
  const frames = last[0]+last[1];
  const chapters = timing.map((lines,i) => {
    const at = lines[0][0]/30;
    const end = (timing[i+1]?.[0][0] ?? frames)/30;
    const k = {enter:0,cut:0,travel:0,second:0,third:0,zoom:0};
    tl.addLabel('chapter'+i, at)
      .to(k, {enter:1,duration:1.3,ease:'power3.out'}, at)
      .to(k, {travel:1,duration:end-at,ease:'none'}, at)
      .to(k, {second:1,duration:1.1,ease:'power2.inOut'}, lines[1][0]/30-.24)
      .to(k, {zoom:1,duration:1.4,ease:'expo.inOut'}, lines[1][0]/30+.85);
    if (lines[2]) tl.to(k, {third:1,duration:1,ease:'power2.inOut'},lines[2][0]/30-.25);
    if (i) tl.to(k, {cut:1,duration:.82,ease:'power2.inOut'},at-.41);
    return {at, end, k, lines, label:story[i][0], turn:lines[1][0]/30-at};
  });
  function local(x,y,angle,scale,paint) {
    g.save(); g.translate(x,y); g.rotate(angle); g.scale(scale,scale); paint(); g.restore();
  }
  function fade(a,paint) {
    if (a<=0) return;
    g.save(); g.globalAlpha *= clamp(a); paint(); g.restore();
  }
  function box(x,y,w,h,c,r=0,edge=null,weight=3) {
    g.beginPath(); g.roundRect(x,y,w,h,r);
    if (c) {g.fillStyle=c; g.fill();}
    if (edge) {g.strokeStyle=edge;g.lineWidth=weight;g.stroke();}
  }
  function line(x,y,u,v,c,w=3) {
    g.beginPath();g.moveTo(x,y);g.lineTo(u,v);g.lineWidth=w;g.strokeStyle=c;g.stroke();
  }
  function disk(x,y,r,c,edge=null,w=3) {
    g.beginPath();g.arc(x,y,r,0,tau);
    if(c){g.fillStyle=c;g.fill();}
    if(edge){g.strokeStyle=edge;g.lineWidth=w;g.stroke();}
  }
  function txt(s,x,y,size,c=ink,align='center',weight=700,max=1500,mono=false) {
    g.font = weight+' '+size+'px '+(mono?'Menlo, Consolas, monospace':'"Pretendard","Apple SD Gothic Neo","Noto Sans KR",sans-serif');
    g.textAlign=align; g.textBaseline='middle'; g.fillStyle=c;
    g.fillText(s,x,y,max);
  }
  function reveal(s,x,y,size,c,p,align='left',max=1300) {
    if(p<=0)return;
    g.save(); g.beginPath(); g.rect(x-max-2,y-size*.72,max*2+4,size*1.38); g.clip();
    txt(s,x,y+size*1.32*(1-p),size,c,align,750,max);g.restore();
  }
  function asterisk(x,y,r,c,angle=0) {
    local(x,y,angle,1,()=>{for(let i=0;i<6;i++){g.rotate(tau/12);box(-r,-r*.104,r*2,r*.208,c);}});
  }
  function tag(s,x,y,w,bg,fg=ink,size=30) {
    box(x-w/2,y-29,w,58,bg,6); txt(s,x,y+1,size,fg,'center',700,w-22);
  }
  function field(bg,fg,t) {
    box(0,0,1600,900,bg);
    fade(.12,()=>{
      for(let x=(t*9)%52;x<1600;x+=52)for(let y=12;y<900;y+=52)box(x,y,2.5,2.5,fg);
    });
  }
  function halo(x,y,r,t,c,count=48) {
    local(x,y,t,1,()=>{
      for(let i=0;i<count;i++){
        g.rotate(tau/count);
        line(0,-r,0,-r+(i%4?9:23),c,i%4?2:4);
      }
    });
  }
  function calendar(x,y,scale,rot,month,date,fg,accent) {
    local(x,y,rot,scale,()=>{
      for(let i=3;i>=0;i--) box(-177+i*7,-191+i*8,354,382,i===0?white:milk,15,ink,5);
      box(-177,-191,354,100,accent,[14,14,0,0],ink,5);
      for(const x of [-120,120])box(x-9,-218,18,60,ink,9);
      txt(month,0,-135,45,fg);
      txt(date,0,66,202,ink,'center',800,327);
    });
  }
  function page(x,y,s,r,color,label,head,foot='') {
    local(x,y,r,s,()=>{
      box(-168,-191,366,410,ink,9);
      box(-180,-204,366,410,color,9,ink,5);
      disk(-137,-157,12,ink); txt(head,-102,-155,26,ink,'left',650,257,true);
      line(-145,-116,150,-116,ink,4);
      txt(label,-145,-37,52,ink,'left',750,298);
      if(foot)txt(foot,-145,49,33,ink,'left',550,295);
      else for(let i=0;i<3;i++)box(-145,35+i*29,[256,220,165][i],10,ink,4);
      for(let i=0;i<37;i++)box(-145+8*i,148,i%4?3:6,27,ink);
    });
  }
  function route(x1,y1,x2,y2,p,c,w=6,curve=0) {
    const pt=k=>[mix(x1,x2,k),mix(y1,y2,k)+4*curve*k*(1-k)];
    g.beginPath();g.moveTo(x1,y1);
    for(let i=1;i<=50;i++)g.lineTo(...pt(i/50));
    g.strokeStyle=c;g.lineWidth=w;g.stroke();
    for(let j=0;j<3;j++)disk(...pt((p+j/3)%1),w*2,c);
  }
  function folder(x,y,s,c,label,opened,slip='') {
    local(x,y,-.035,s,()=>{
      box(-182,-104,378,248,ink,16);
      box(-190,-130,167,81,c,15,ink,5);
      box(-190,-98,378,230,c,14,ink,5);
      box(-157,-82-opened*110,309,204,white,8,ink,4);
      if(slip)txt(slip,0,-36-opened*110,37,ink,'center',700,270);
      box(-195,-59+opened*26,388,196-opened*26,c,15,ink,5);
      line(-158,3+opened*20,151,3+opened*20,ink,3);
      txt(label,-153,68,40,ink,'left',700,310);
    });
  }
  function lens(x,y,r,color) {
    line(x+r*.7,y+r*.7,x+r*1.42,y+r*1.42,ink,r*.31);
    line(x+r*.77,y+r*.77,x+r*1.38,y+r*1.38,color,r*.21);
    disk(x,y,r,null,ink,r*.17);disk(x,y,r,null,color,r*.10);
  }
  function bubble(x,y,scale,r,col,s,left=true) {
    local(x,y,r,scale,()=>{
      box(-214,-52,440,128,ink,36);
      box(-222,-63,440,128,col,36,ink,5);
      const a=left?-156:156;
      g.fillStyle=col;g.beginPath();g.moveTo(a-21,54);g.lineTo(a+(left?-24:24),92);
      g.lineTo(a+27,54);g.fill();
      txt(s,0,3,39,ink,'center',700,396);
    });
  }
  function intro(t,{enter,second,travel}) {
    field(blue,milk,t);
    const z=.94+.04*travel;
    local(1150,433,-.13+.06*sin(t*1.1),z,()=>{
      disk(0,0,345,ink);disk(0,0,308,pale);
      halo(0,0,330,-t*.18,milk,60);
      for(let i=0;i<3;i++){
        const a=t*.42+i*tau/3;
        disk(349*cos(a),349*sin(a),19,[gold,aqua,coral][i],ink,4);
      }
      calendar(0,6,1.1,0,second<.55?'5월':'6월',second<.55?'28':'?',ink,second<.55?gold:aqua);
      for(let i=0;i<3;i++){
        const p=phase(t,.14+(2-i)*.41,.86);
        if(p<1)fade(1-p**4,()=>calendar(-42-36*i+510*p,-17*i-430*p,1.08-p*.3,
          -.1*i+p*1.33,'5월',String(29+i),ink,white));
      }
    });
    asterisk(136,235,48,gold,t*.45);
    txt('개인 지식 베이스',215,239,42,milk,'left');
    fade(1-second,()=>reveal('왜 28일이었을까?',84,415,92,milk,.87+.13*enter,'left',736));
    reveal('이번 달도 28일?',84,415,94,milk,second,'left',695);
    box(89,513,90+580*enter,8,gold);
    txt('월간 보고서의 마감일을 따라가 봅니다',91,587,37,milk,'left',500,680);
    tag('가상 사례',172,697,163,ink,milk,28);
  }
  function collect(t,{enter,second,zoom},turn) {
    field(milk,ink,t);
    reveal('도구마다 다른 기록',90,177,70,ink,enter);
    const labels=['보고서를 만들까요?', '5월 마감일은 28일', '표를 갱신했어요.'];
    const colors=[pale,gold,aqua];
    for(let i=0;i<3;i++){
      const y=337+164*i, p=phase(t,turn-.05+i*.48,1.42);
      const x=345+18*sin(2*t+i);
      const b=phase(t,.15+i*.24,.8);
      if(i===1 || second>.1)fade(.46,()=>line(x,y,1320,y,ink,3));
      local(x-600*(1-b),y+7*cos(t*1.8+i),0,1,()=>{
        bubble(0,0,.99,.037*sin(t+i),colors[i],labels[i],i%2===0);
      });
      if(p>0) {
        const px=mix(x+193,1325,p);
        local(px,y,(1-p)*-.4,.54+.46*p,()=>{
          box(-172,-50,344,100,colors[i],11,ink,4);
          disk(-133,0,14,ink);
          txt(['질문','마감일','작업 결과'][i],-99,2,34,ink,'left');
          for(let j=0;j<10;j++)box(69+7*j,-19,j%3?3:5,38,ink);
        });
      }
    }
    local(823,499,0,enter,()=>{
      box(-127,-253,254,510,blue,32,ink,6);
      for(let i=-1;i<=1;i++) {
        local(0,i*161,(i%2?1:-1)*t*.9,1,()=>{
          asterisk(0,0,54,i?white:gold);disk(0,0,21,ink); disk(0,0,10,milk);
        });
      }
    });
    reveal('공통 이벤트',1325,179,57,blue,second,'center');
    fade(1-second,()=>{txt('어디에 남아 있을까?',1250,341,48,ink);lens(1215+60*sin(t*1.6),533+28*cos(1.7*t),117,coral);});
    fade(zoom,()=>tag('읽기 전용 수집',822,749,265,ink,milk));
  }
  function classify(t,{enter,second,zoom}) {
    field(aqua,ink,t);
    reveal('작업 폴더로 프로젝트를 찾습니다',800,172,65,ink,enter,'center');
    const p=phase(t,1.15,1.6),q=phase(t,4.2,1.4);
    local(800,319,0,1,()=>{
      box(-475,-54,950,108,white,10,ink,5);
      box(-449,-37,Math.max(1,p*144+q*313),74,gold,7);
      txt('/ 작업 / 월간 보고서 / 5월',-415,1,52,ink,'left',650,820);
      disk(402,0,18,blue);
    });
    const xs=[302,800,1298];
    xs.forEach((x,i)=>{
      const target=i===1;
      fade(enter,()=>route(800,372,x,581,t*.42,target?blue:ink,target?7:3,-48));
      const lift=i===0?p*(1-q):target?q:zoom;
      folder(x,650-22*lift,.92+.10*lift,target?gold:i===2?milk:pale,['작업','월간 보고서','미분류'][i],lift,
             ['상위 폴더','5월 대화','경로 불일치'][i]);
    });
    fade(second,()=>asterisk(994,499,42,blue,t*1.7));
  }
  function storeScene(t,{enter,second,zoom},turn) {
    field(ink,pale,t);
    const p=phase(t,1.6,1.9);
    reveal('변경 이력은 그대로',88,175,68,white,enter);
    reveal('검색은 최신 내용으로',1514,175,62,aqua,second,'right');
    local(346+48*second,467,0,.82,()=>{
      for(let i=5;i>=0;i--) {
        const h=i*55-67+sin(t*2+i*.34)*6;
        const col=i===0?gold:i===2?aqua:blue;
        local(0,h,0,1,()=>{
          box(-254,-25,508,137,col,39,ink,6);
          disk(-205,59,13,ink);line(-145,59,180,59,ink,6);
          g.beginPath();g.ellipse(0,-8,254,77,0,0,tau);
          g.fillStyle=i?milk:gold;g.fill();g.lineWidth=6;g.strokeStyle=ink;g.stroke();
        });
      }
      txt('SQLite',0,-72,46,ink,'center',700,320,true);
    });
    fade(1-second,()=>page(854-330*second,523,.85-.13*p-.32*second,.10,pale,'5월 마감','v.01','날짜 확인 중'));
    local(mix(1340,1220,p)-495*zoom,mix(367,434,p),
          -.22+.12*p,.37+.47*p-.24*zoom,()=>{
      page(0,0,1,0,gold,'5월 마감','v.02','28일로 확정');
    });
    fade(zoom,()=>{
      route(816,483,1119,483,t*.55,aqua,6,0);
      local(1265,508,.02*sin(t),.97,()=>{
        disk(0,0,235,blue);halo(0,0,219,t*.5,pale);
        txt('FTS5',0,-119,58,milk,'center',700,335,true);
        tag('마감  ·  28일',0,48,300,gold,ink,33);
        lens(5*sin(t*2),46,123,white);
      });
    });
    txt('로컬 저장소',372,750,34,milk);
  }
  function source(t,{enter,second,zoom}) {
    field(milk,ink,t);
    local(800,461,0,1+.12*zoom,()=>{
      route(-435,25,410,25,t*.41,blue,7,-107);
      local(-420+78*zoom,0,-.09,1-.22*zoom,()=>{
        disk(0,0,232,blue);
        halo(0,0,207,-.3*t,pale);
        asterisk(0,-63,83,gold,t*.49);
        txt('지식 허브',0,80,54,milk);
      });
      const scale=.75+.26*zoom;
      local(421-154*zoom,-25,.13-.13*zoom,scale,()=>{
        for(let i=4;i>=0;i--)local(0,0,(-.09*i)*(1-.64*second),1,()=>{
          page(11*i,4*i,1,0,i?i%2?pale:aqua:white,'집계 기준','월간 보고서','');
        });
        box(-153,18,311,119,white);
        box(-150,34,5+292*zoom,71,gold);
        reveal('매달 마지막 날',-135,72,39,ink,second,'left',274);
      });
      const x=-139+104*second;
      local(x,-69-10*sin(t),0,1,()=>{disk(0,0,38,coral,ink,4);txt('→',0,0,42,ink);});
    });
    reveal('이번 달의 기준은 어디에 있을까?',800,146,64,ink,enter,'center');
    fade(1-zoom,()=>tag('원본 위치 안내',390,767,311,blue,white));
    fade(zoom,()=>tag('프로젝트 원본',1100,758,320,ink,white));
  }
  function search(t,{enter,second,third},turn) {
    field(blue,milk,t);
    const flight=phase(t,turn+.75,1.12);
    local(807-381*second,430,0,.99-.16*second,()=>{
      halo(0,0,316,t*.27,milk,60);
      calendar(-28,10,1.1,-.12,'5월','28',ink,gold);
      local(182,-164,.12,1,()=>{disk(0,0,86,coral,ink,4);txt('?',0,6,115,ink);});
    });
    fade(1-second,()=>reveal('사흘 먼저 마감한 이유는?',800,763,56,milk,enter,'center'));
    fade(second,()=>{
      local(1088,271,0,second,()=>{
        box(-361,-67,722,134,white,65,ink,6);
        lens(-286,-7,29,blue);
        txt(flight<.3?'마':'마감',-215,3,56,ink,'left');
        box(-103, -29,5,62,blue);
        tag('대화 검색',214,0,201,ink,white,30);
      });
      for(let i=0;i<3;i++) {
        const y=423+i*118;
        fade(phase(t,turn+.38+i*.2,.71)*(1-third),()=>{
          box(740,y-34,666,80,pale,9);
          txt(['5월 보고서 초안','마감 일정 조정','6월 보고서 준비'][i],i===1?781:1015,y+9,34,ink,'left');
          disk(1356,y+5,14,i===1?coral:blue);
        });
      }
      fade(flight*(1-third),()=>lens(870,385+160*flight,111,gold));
      fade(third,()=>{
        bubble(1060,485,1.38,-.035,gold,'제출 기한이 바뀌었어요.');
        bubble(1147,672,1.39,.04,white,'5월만 28일에 마감해요.',false);
      });
    });
  }
  function repeat(t,{enter,second,zoom}) {
    field(gold,ink,t);
    reveal('예외를 다시 썼다면?',88,162,72,ink,enter);
    const join=zoom*.9;
    for(let i=0;i<2;i++){
      const dir=i===0?-1:1;
      const p=phase(t,.6+1.5*i,1.1);
      const x=800+dir*(326+154*second);
      local(x,466+30*sin(t*1.7+i*3),dir*.083,.91-.23*join,()=>{
        page(0,0,1,0,white,'마감일 28일',i?'세션 B':'세션 A','지난달 기준 적용');
        local(96,125,-.25,p,()=>{
          box(-123,-50,246,100,milk,6,coral,10);
          txt('오류 수정',0,5,47,'#aa2a16');
        });
      });
      fade(second,()=>route(x-dir*148,466,800,466,t*.62,ink,6,dir*60));
    }
    fade(1-second,()=>asterisk(800,455,57,blue,t));
    local(800,466,0,second,()=>{
      disk(0,0,213,blue,ink,7);halo(0,0,192,t*.52,white);
      txt('큐레이터',0,-46,56,white);txt('근거 2건',0,47,53,gold);
    });
    fade(zoom,()=>tag('서로 다른 세션에서 근거를 모읍니다',800,753,659,ink,white,34));
  }
  function review(t,{enter,second,third,zoom},turn) {
    field(milk,ink,t);
    const s=1-.2*second;
    local(800-278*second,443,.04*(1-enter),s,()=>{
      for(let i=3;i>=0;i--)box(-505+i*9,-245+11*i,1010,491,i?i%2?blue:ink:white,12,ink,5);
      tag('규칙 제안',-346,-159,208,blue,white,35);
      for(let i=0;i<3;i++)disk(325+i*48,-160,12,[blue,gold,coral][i]);
      line(-447,-93,443,-93,ink,4);
      reveal('예외가 적용되는 달을 확인한다',-443,12,64,ink,enter,'left',895);
      box(-442,76,Math.max(1,880*phase(t,1.12,1.93)),12,gold);
      txt('적용 시점  /  보고서 집계 전',-440,158,37,ink,'left',550);
    });
    fade(second,()=>{
      route(935,437,1230,437,t*.61,blue,6,-12);
      local(1240,443,0,second,()=>{
        disk(0,0,195,ink);halo(0,0,173,-t*.6,milk);
        fade(1-zoom,()=>asterisk(0,0,103,aqua,-t*2));
        fade(zoom,()=>{
          disk(0,-51,54,gold);box(-97,17,194,82,gold,[77,77,5,5]);
          if(third>0)local(113,82,0,third,()=>{
            disk(0,0,76,aqua,ink,6);line(-31,0,-4,24,ink,12);line(-4,24,37,-27,ink,12);
          });
        });
      });
      txt(zoom<.5?'자동 검증':'사람의 검토',1240,709,44,ink);
      const sweep=phase(t,turn+.22,1.27);
      if(sweep<1)box(106,238+sweep*405,840,10,blue);
    });
    fade(third,()=>{
      local(794,565,-.23,1.6-.6*third,()=>{
        box(-135,-55,270,110,milk,4,blue,10);txt('승인',0,2,68,blue);
      });
      tag('규칙 반영   +   결정 기록',527,732,475,ink,white,35);
    });
  }
  function finale(t,{enter,second,third}) {
    field(ink,white,t);
    const a=1-second;
    fade(a,()=>{
      halo(800,450,322,-.28*t,milk,60);
      local(800,443,.15-.15*enter,.7+enter*.57,()=>{
        calendar(0,0,1,0,'6월','30',ink,aqua);
      });
      reveal('5월의 예외',241,412,57,pale,enter,'center');
      txt('28일',242,502,75,pale);
      line(122,518,124+242*phase(t,1,1),486,coral,11);
      fade(phase(t,1.84,1.15),()=>{txt('6월의 기준',1350,412,57,milk);txt('월말',1350,504,78,aqua);});
    });
    const nodes=[[milk,'원본','현재 기준'],[gold,'기록','당시 이유'],[aqua,'사람','적용 판단']];
    fade(second,()=>{
      line(325,455,325+950*second,455,milk,4);
      for(let j=0;j<9;j++)disk(325+950*((j/9+t*.18)%1),455,8,milk);
      nodes.forEach(([c,label,detail],i)=>{
        const v=i===2?third:second;
        local(800+(i-1)*487*second,455,0,second,()=>{
          disk(0,0,174,ink);halo(0,0,175,t*.21*(i===1?-1:1),c,36);
          disk(0,0,147,v>.42?c:ink,c,4);
          if(i===0) local(0,-50,-.09,1,()=>{box(-44,-54,88,107,white,5,ink,5);for(let k=0;k<3;k++)line(-26,-26+22*k,26,-26+22*k,ink,6);});
          if(i===1){bubble(0,-40,.41,-.12,milk,'');for(let k=-1;k<=1;k++)disk(k*28,-40-k*3,6,ink);}
          if(i===2) {disk(0,-72,25,v>.42?ink:c);box(-49,-42,98,42,v>.42?ink:c,[40,40,0,0]);}
          txt(label,0,67,55,v>.42?ink:c);
          reveal(detail,0,250,55,c,v,'center');
        });
      });
      reveal('다음 작업을 시작할 때',800,161,70,white,second,'center');
    });
  }
  const scenes=[intro,collect,classify,storeScene,source,search,repeat,review,finale];
  function scene(i,time) {
    const {at,k,turn}=chapters[i],t=Math.max(0,time-at);
    g.save(); scenes[i](t,k,turn); g.restore();
    const c=[0,3,5,8].includes(i)?milk:ink;
    asterisk(99,61,18,c,t*.6);
    txt('FOODIE  /  KNOWLEDGE SYSTEM',137,63,22,c,'left',600,460,true);
    txt(String(i+1).padStart(2,'0')+'   /   '+chapters[i].label,1511,64,26,c,'right',650);
  }
  function draw(frame,cc=true) {
    const f=Math.min(frames-1,Math.max(0,frame));
    const time=f/30;
    tl.seek(time);
    g.setTransform(canvas.width/1600,0,0,canvas.height/900,0,0);
    g.lineJoin='round';g.lineCap='round';
    const index=chapters.findLastIndex(v=>v.at<=time);
    const cut=chapters.findIndex(c=>c.k.cut>0 && c.k.cut<1);
    if(cut>0) {
      const p=chapters[cut].k.cut, x=-270+p*2140;
      scene(cut-1,time);
      if(cut===3 || cut===5 || cut===8) {
        const r=p*1010;
        g.save();g.beginPath();g.arc(800,450,r,0,tau);g.clip();scene(cut,time);g.restore();
        disk(800,450,r,null,cut===8?aqua:gold,48);
        disk(800,450,r+31,null,ink,8);
      } else {
      g.save();g.beginPath();g.moveTo(-500,0);g.lineTo(x+200,0);g.lineTo(x-200,900);
      g.lineTo(-500,900);g.closePath();g.clip();scene(cut,time);g.restore();
      line(x+200,0,x-200,900,cut%2?gold:coral,65);
      line(x+122,0,x-278,900,ink,12);
      asterisk(x,450,92,cut%2?ink:milk,p*tau);
      }
    } else scene(index,time);
    const lineIndex = timing[index].findLastIndex(([at])=>at<=f);
    const caption=story[index][lineIndex+1];
    if(cc) {
      const [at,n]=timing[index][lineIndex],dt=(f-at)/30,tail=(at+n-f)/30;
      fade(Math.min(clamp((dt-(lineIndex?0:.28))*7),clamp((tail-.04)*7)),()=>{
        box(56,801,1488,80,'#071226',12);
        txt(caption,800,842,43,white,'center',600,1440);
      });
    }
    return {index,caption};
  }
  return {draw,chapters,frames};
}
