import {makeScene2D, Rect, Txt, Line, Circle} from '@motion-canvas/2d';
import {all, createRef, waitFor} from '@motion-canvas/core';

export default makeScene2D(function* (view) {
  view.fill('#090D16');
  const introTitle = createRef<Txt>();
  const introSub = createRef<Txt>();
  const coinHalo = createRef<Circle>();
  const coin = createRef<Circle>();
  const title = createRef<Txt>();
  const subtitle = createRef<Txt>();
  const card24 = createRef<Rect>();
  const card21 = createRef<Rect>();
  const bar24 = createRef<Rect>();
  const bar21 = createRef<Rect>();
  const pct24 = createRef<Txt>();
  const pct21 = createRef<Txt>();
  const footer = createRef<Txt>();
  const qualifier = createRef<Txt>();
  const divider = createRef<Line>();

  view.add(
    <>
      <Circle ref={coinHalo} x={0} y={-120} size={420} stroke="#8A642B" lineWidth={3} opacity={0} scale={0.72}/>
      <Circle ref={coin} x={0} y={-120} size={300} fill="#C9973E" stroke="#F4D27A" lineWidth={8} opacity={0} scale={0.72}>
        <Circle size={238} stroke="#6E4C20" lineWidth={3} opacity={0.72}/>
        <Txt text="ذهب" fontFamily="Noto Sans Arabic" fontSize={88} fontWeight={800} fill="#241A0B"/>
      </Circle>
      <Txt ref={introTitle} text="بتشتري ذهب؟" fontFamily="Noto Sans Arabic" fontSize={82} fontWeight={800} fill="#FFFFFF" y={190} opacity={0}/>
      <Txt ref={introSub} text="خلي قرارك مبني على فهم" fontFamily="Noto Sans Arabic" fontSize={42} fill="#D8C28A" y={300} opacity={0}/>

      <Txt ref={title} text="الفرق مش في الرقم بس" fontFamily="Noto Sans Arabic" fontSize={76} fontWeight={800} fill="#FFFFFF" y={-790} opacity={0}/>
      <Txt ref={subtitle} text="نِسَب شائعة لنقاء العيار" fontFamily="Noto Sans Arabic" fontSize={42} fill="#D8C28A" y={-600} opacity={0}/>
      <Rect ref={card24} x={-980} y={-330} width={850} height={390} radius={34} fill="#171E2B" stroke="#B98A35" lineWidth={3} opacity={0}>
        <Txt text="عيار ٢٤" fontFamily="Noto Sans Arabic" fontSize={64} fontWeight={800} fill="#F4D27A" y={-112}/>
        <Txt text="أنقى للسبائك" fontFamily="Noto Sans Arabic" fontSize={38} fill="#FFFFFF" y={-42}/>
        <Rect ref={bar24} x={0} y={48} width={0} height={28} radius={14} fill="#E7B94F"/>
        <Txt ref={pct24} text="٩٩٫٩٪" fontFamily="Noto Sans Arabic" fontSize={52} fontWeight={800} fill="#FFFFFF" y={125} opacity={0}/>
      </Rect>
      <Line ref={divider} points={[[-350, -70],[350,-70]]} stroke="#4B5361" lineWidth={3} end={0}/>
      <Rect ref={card21} x={980} y={330} width={850} height={390} radius={34} fill="#171E2B" stroke="#8A9AAF" lineWidth={3} opacity={0}>
        <Txt text="عيار ٢١" fontFamily="Noto Sans Arabic" fontSize={64} fontWeight={800} fill="#E5EAF2" y={-112}/>
        <Txt text="الأشهر في المشغولات" fontFamily="Noto Sans Arabic" fontSize={38} fill="#FFFFFF" y={-42}/>
        <Rect ref={bar21} x={0} y={48} width={0} height={28} radius={14} fill="#B9C4D4"/>
        <Txt ref={pct21} text="٨٧٫٥٪" fontFamily="Noto Sans Arabic" fontSize={52} fontWeight={800} fill="#FFFFFF" y={125} opacity={0}/>
      </Rect>
      <Txt ref={footer} text="اختار حسب هدفك وتكلفة الشراء والبيع" fontFamily="Noto Sans Arabic" fontSize={38} fill="#F4D27A" y={735} opacity={0}/>
      <Txt ref={qualifier} text="النسب الشائعة وقد تختلف حسب الدمغة والمنتج" fontFamily="Noto Sans Arabic" fontSize={27} fill="#AEB7C6" y={820} opacity={0}/>
    </>
  );

  // A calm, confident gold reveal gives the facts an emotional entry point.
  yield* all(
    coinHalo().opacity(0.55, 0.45),
    coinHalo().scale(1, 0.85),
    coin().opacity(1, 0.55),
    coin().scale(1, 0.85),
    introTitle().opacity(1, 0.55),
    introSub().opacity(1, 0.65),
  );
  yield* waitFor(0.65);
  yield* all(
    coinHalo().opacity(0, 0.35),
    coin().opacity(0, 0.35),
    introTitle().opacity(0, 0.35),
    introSub().opacity(0, 0.35),
    title().opacity(1, 0.45),
    title().y(-720, 0.65),
    subtitle().opacity(1, 0.55),
  );

  // Choices enter from opposite sides, then the comparison fills in.
  yield* all(
    card24().opacity(1, 0.45),
    card24().x(0, 0.55),
    card21().opacity(1, 0.45),
    card21().x(0, 0.55),
    divider().end(1, 0.5),
  );
  yield* all(bar24().width(690, 0.9), pct24().opacity(1, 0.5));
  yield* all(bar21().width(604, 0.9), pct21().opacity(1, 0.5));
  yield* all(footer().opacity(1, 0.55), qualifier().opacity(1, 0.65));
  yield* waitFor(2.0);
});
