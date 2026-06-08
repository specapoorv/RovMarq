import { useEffect, useState } from 'react';
import { useDrill } from '../ros/hooks/useDrill';
import { usePump } from '../ros/hooks/usePump';
import { useServoLid } from '../ros/hooks/useServoLid';
import { useStepper } from '../ros/hooks/useStepper';
import { useWeights } from '../ros/hooks/useWeights';
import { usePublisher } from '../ros/hooks/usePublisher';
import { TOPICS } from '../ros/topics';

const SLIDER_CSS = `
  .astro-slider {
    -webkit-appearance: none;
    appearance: none;
    height: 3px;
    background: #1f2937;
    outline: none;
    border-radius: 0;
    cursor: pointer;
  }
  .astro-slider::-webkit-slider-thumb {
    -webkit-appearance: none;
    width: 8px;
    height: 8px;
    background: #dc2626;
    border-radius: 1px;
    cursor: pointer;
    margin-top: -3px;
  }
  .astro-slider::-moz-range-track { height: 3px; background: #1f2937; }
  .astro-slider::-moz-range-thumb { width: 8px; height: 8px; background: #dc2626; border: none; border-radius: 1px; }
`;

export function AstrobioPanel() {

  const drill   = useDrill();
  const pump    = usePump();
  const stepper = useStepper();
  const { data: weightsData } = useWeights();

  const { publish: publishPump } = usePublisher(TOPICS.PUMP, "std_msgs/msg/Int32");
  const { publish: publishLid1 } = usePublisher(TOPICS.LID1, "std_msgs/msg/Int32");
  const { publish: publishLid2 } = usePublisher(TOPICS.LID2, "std_msgs/msg/Int32");
  const { publish: publishLid3 } = usePublisher(TOPICS.LID3, "std_msgs/msg/Int32");

  const [pumpCommand,      setPumpCommand]     = useState(0);
  const [lid1State,        setLid1State]       = useState("CLOSED");
  const [lid2State,        setLid2State]       = useState("CLOSED");
  const [lid3State,        setLid3State]       = useState("CLOSED");
  const [collectionBoxPos, setCollectionBoxPos] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => { publishPump({ data: pumpCommand }); }, 50);
    return () => clearInterval(interval);
  }, [pumpCommand]);

  const drillState = drill.data?.state ?? '—';
  const pumpState  = pump.data?.state  ?? '—';

  const lidStates     = [lid1State,    lid2State,    lid3State];
  const lidSetters    = [setLid1State, setLid2State, setLid3State];
  const lidPublishers = [publishLid1,  publishLid2,  publishLid3];

  const weights = [
    { label: "Box 1", value: weightsData?.weight1 ?? null },
    { label: "Box 2", value: weightsData?.weight2 ?? null },
    { label: "Box 3", value: weightsData?.weight3 ?? null },
  ];

  const row      = "flex items-center";
  const label    = "text-gray-300 text-sm w-20 shrink-0";
  const val      = "text-white text-xs w-8 text-right shrink-0";
  const base     = "px-3 py-0.5 text-[10px] font-mono tracking-wider rounded border";
  const btnOn    = `${base} border-green-600 bg-green-900/30 text-green-400 hover:bg-green-700/50`;
  const btnOff   = `${base} border-gray-600  bg-gray-900/30  text-gray-400  hover:bg-gray-700/50`;
  const btnRev   = `${base} border-red-600   bg-red-900/30   text-red-400   hover:bg-red-700/50`;
  const btnOpen  = `${base} border-green-600 bg-green-900/30 text-green-400 hover:bg-green-700/50`;
  const btnClose = `${base} border-red-600   bg-red-900/30   text-red-400   hover:bg-red-700/50`;

  return (
    <>
      <style>{SLIDER_CSS}</style>
      <div className="bg-black/40 backdrop-blur-sm border-2 border-red-600 rounded-xl p-2 w-full h-full font-mono overflow-y-auto">

        <h2 className="text-red-600 font-semibold text-left mb-2 text-2xl border-b border-red-600">
          Controls Panel
        </h2>

        <div className="flex flex-col">

          <p className="text-gray-500 text-sm uppercase tracking-widest mb-1">Actuators</p>

          {/* DRILL — read only, controlled by test node */}
          <div className={row}>
            <span className={label}>Drill</span>
            <span className={val}>{drillState}</span>
          </div>

          {/* PUMP */}
          <div className={row}>
            <span className={label}>Pump</span>
            <span className={val}>{pumpState}</span>
            <div className="flex gap-1.5 ml-auto">
              <button onClick={() => setPumpCommand(1)}  className={btnOn}>ON</button>
              <button onClick={() => setPumpCommand(0)}  className={btnOff}>OFF</button>
              <button onClick={() => setPumpCommand(-1)} className={btnRev}>REV</button>
            </div>
          </div>

          <p className="text-gray-500 text-sm uppercase tracking-widest mt-3 mb-1">Sample Boxes</p>

          {[1, 2, 3].map((id) => (
            <div key={id} className={row}>
              <span className={label}>Box {id}</span>
              <span className="text-gray-600 text-xs w-12">{lidStates[id - 1]}</span>
              <div className="flex ml-auto">
                <button
                  onClick={() => { lidPublishers[id-1]({ data: 180 }); lidSetters[id-1]("OPEN"); }}
                  className={btnOpen}
                >OPEN</button>
                <button
                  onClick={() => { lidPublishers[id-1]({ data: 0 }); lidSetters[id-1]("CLOSED"); }}
                  className={btnClose}
                >CLOSE</button>
              </div>
            </div>
          ))}

          {/* <p className="text-gray-500 text-sm uppercase tracking-widest mt-3 mb-1">Collection Box</p> */}

          <div className={row}>
            <span className={label}>Position</span>
            <input
              type="range"
              min={0}
              max={15}
              step={0.5}
              value={collectionBoxPos}
              onChange={(e) => setCollectionBoxPos(Number(e.target.value))}
              className="astro-slider flex-1 min-w-0"
            />
            <span className="text-gray-400 text-xs w-14 shrink-0 text-right tabular-nums">
              {collectionBoxPos} cm
            </span>
          </div>

          <p className="text-gray-500 text-sm uppercase tracking-widest mt-3 mb-2">Weights</p>

          <div className="grid grid-cols-3 gap-x-4">
            {weights.map(({ label: boxLabel, value }) => (
              <div key={boxLabel} className="flex gap-2">
                <span className="text-white text-sm shrink-0">{boxLabel}</span>
                <span className="text-gray-500 text-sm tabular-nums">
                  {value !== null ? `${value.toFixed(1)} g` : '—'}
                </span>
              </div>
            ))}
          </div>

        </div>
      </div>
    </>
  );
}