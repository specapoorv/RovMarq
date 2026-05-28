import { NetworkStatus } from "./components/NetworkStatus";
import { RoverInfo } from "./components/RoverInfo";
import { Title } from "./components/Title";
import { CameraPanel } from "./components/CameraPanel";
import CameraFeed from "./components/CameraFeed";
import { VisionInfo } from "./components/VisionInfo";
import { AstrobioPanel } from "./components/AstrobioPanel";

import React, { useState, useEffect } from "react";
import { NeonAnveshakLogo } from "./components/NeonAnveshakLogo";
import { MapPanel } from "./components/MapPanel";
import { ArmVisualizer } from "./components/ArmVisualizer";
import { AugerVisualizer } from './components/AugerVisualizer';
import OrinHealthPanel from "./components/OrinHealthPanel";

import './index.css';
import { DrillPanel } from "./components/DrillPanel";
import { PumpPanel } from "./components/PumpPanel";
import { LidPanel } from "./components/LidPanel";
import { StepperPanel } from "./components/StepperPanel";

function App() {
  const [activeTab, setActiveTab] = useState('maintenance');
  const [isStarting, setIsStarting] = useState(false);
  const [showUI, setShowUI] = useState(false);
  const [scale, setScale] = useState(window.innerWidth / BASE_WIDTH);

  useEffect(() => {
    const handleResize = () => {
      setScale(Math.min(window.innerWidth / BASE_WIDTH, window.innerHeight / BASE_HEIGHT));
    };
    window.addEventListener('resize', handleResize);
    handleResize();
    return () => window.removeEventListener('resize', handleResize);
  }, []);

  const handleStart = () => {
    setIsStarting(true);
    setTimeout(() => setShowUI(true), 200);
  };

  return (
    // Outer shell: full viewport, clips overflow, dark bg
    <div style={{ width: '100vw', height: '100vh', overflow: 'hidden', background: '#0c0a09' }}>

      {/* Scaled inner canvas fixed at 1920x1080 */}
      <div
        style={{
          width: `${BASE_WIDTH}px`,
          height: `${BASE_HEIGHT}px`,
          transform: `scale(${scale})`,
          transformOrigin: 'top left',
          position: 'relative',
        }}
      >

        {/* Start Screen */}
        {!isStarting && (
          <div
            onClick={handleStart}
            className="absolute inset-0 flex flex-col items-center justify-center cursor-pointer z-50 bg-stone-950"
          >
            <NeonAnveshakLogo />
          </div>
        )}

        {/* Expanding Container */}
        <div
          className={`relative bg-stone-950 transition-transform duration-500 ease-out origin-center ${
            isStarting ? "scale-100" : "scale-0"
          }`}
          style={{ width: `${BASE_WIDTH}px`, height: `${BASE_HEIGHT}px`, padding: '24px' }}
        >

          {/* Corner Borders */}
          <div className="absolute top-0 left-0 w-16 h-16 border-t-4 border-l-4 border-red-600 rounded-tl-3xl pointer-events-none"></div>
          <div className="absolute top-0 right-0 w-16 h-16 border-t-4 border-r-4 border-red-600 rounded-tr-3xl pointer-events-none"></div>
          <div className="absolute bottom-0 left-0 w-16 h-16 border-b-4 border-l-4 border-red-600 rounded-bl-3xl pointer-events-none"></div>
          <div className="absolute bottom-0 right-0 w-16 h-16 border-b-4 border-r-4 border-red-600 rounded-br-3xl pointer-events-none"></div>

          {/* Internal UI */}
          <div
            className={`transition-opacity duration-700 ease-in-out h-full w-full flex flex-col ${
              showUI ? "opacity-100" : "opacity-0"
            }`}
          >
            <Title />

            {/* Tab Navigation */}
            <div className="flex gap-4 mt-4 mb-2 font-mono">
              <button
                onClick={() => setActiveTab('maintenance')}
                className={`px-4 py-1 border rounded-lg ${activeTab === 'maintenance' ? 'bg-red-600 text-black' : 'text-red-600 border-red-600'}`}
              >
                MAINTENANCE MISSION
              </button>
              <button
                onClick={() => setActiveTab('navigation')}
                className={`px-4 py-1 border rounded-lg ${activeTab === 'navigation' ? 'bg-red-600 text-black' : 'text-red-600 border-red-600'}`}
              >
                NAVIGATION MISSION
              </button>
              <button
                onClick={() => setActiveTab('astrobio')}
                className={`px-4 py-1 border rounded-lg ${activeTab === 'astrobio' ? 'bg-red-600 text-black' : 'text-red-600 border-red-600'}`}
              >
                SCIENCE MISSION
              </button>
            </div>

            {/* Tab Content */}
            <div className="flex-1 min-h-0">

              {/* MAINTENANCE */}
              {activeTab === 'maintenance' && (
                <div className="grid h-full gap-2" style={{ gridTemplateColumns: '1fr 1fr' }}>

                  {/* Left column */}
                  <div className="flex flex-col gap-2 min-h-0">
                    <div className="flex-[2] min-h-0"><ArmVisualizer /></div>
                    <div className="flex-[1] grid grid-cols-3 gap-2 min-h-0">
                      <NetworkStatus />
                      <CameraPanel />
                      <VisionInfo />
                    </div>
                  </div>

                  {/* Right column — two feeds stacked
                  <div className="flex flex-col gap-2 min-h-0">
                    <div className="flex-1 min-h-0"><CameraFeed feed_name="1" /></div>
                    <div className="flex-1 min-h-0"><CameraFeed feed_name="2" /></div>
                  </div> */}

                </div>
              )}

              {/* NAVIGATION */}
              {activeTab === 'navigation' && (
                <div className="grid h-full gap-2" style={{ gridTemplateColumns: '3fr 3fr' }}>

                  {/* Left column */}
                  <div className="flex flex-col gap-2 min-h-0">
                    <div className="flex-2"><MapPanel /></div>
                    <div className="flex-1 grid grid-cols-3 gap-130 min-h-0">
                      <ArmVisualizer />
                      <OrinHealthPanel />
                      {/* <CameraPanel /> */}
                      <RoverInfo />
                    </div>
                  </div>

                  {/* Right column */}  
                  <div className="flex flex-col gap-2 min-h-0">
                    {/* <div className="flex-1 min-h-0"><CameraFeed feed_name="1" /></div> */}
                    <div className="flex-[0.4] min-h-0">
                      <div className="grid grid-cols-2 gap-2 h-full">
                        {/* <CameraFeed feed_name="2" /> */}
                        <NetworkStatus />
                      </div>
                    </div>
                  </div>

                </div>
              )}

              {/* SCIENCE */}
              {activeTab === 'astrobio' && (
                <div className="h-full">
                  <AstrobioPanel />
                </div>
              )}

            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;