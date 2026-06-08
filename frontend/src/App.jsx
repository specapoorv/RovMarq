import { NetworkStatus } from "./components/NetworkStatus";
import { RoverInfo } from "./components/RoverInfo";
import { Title } from "./components/Title";
import { CameraPanel } from "./components/CameraPanel";
import CameraFeed from "./components/CameraFeed";
import { VisionInfo } from "./components/VisionInfo";
import { AstrobioPanel } from "./components/AstrobioPanel";

import React, { useState } from "react";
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

  const handleStart = () => {
    setIsStarting(true);
    setTimeout(() => setShowUI(true), 200);
  };

  return (
    <div className="bg-stone-950 w-screen h-screen overflow-hidden relative p-2">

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
        className={`relative w-full h-full p-[1.5vh] flex flex-col transition-transform duration-500 ease-out origin-center ${
          isStarting ? "scale-100" : "scale-0"
        }`}
      >

        {/* Corner Borders */}
        <div className="absolute top-0 left-0 w-16 h-16 border-t-4 border-l-4 border-red-600 rounded-tl-3xl pointer-events-none z-10"></div>
        <div className="absolute top-0 right-0 w-16 h-16 border-t-4 border-r-4 border-red-600 rounded-tr-3xl pointer-events-none z-10"></div>
        <div className="absolute bottom-0 left-0 w-16 h-16 border-b-4 border-l-4 border-red-600 rounded-bl-3xl pointer-events-none z-10"></div>
        <div className="absolute bottom-0 right-0 w-16 h-16 border-b-4 border-r-4 border-red-600 rounded-br-3xl pointer-events-none z-10"></div>

        {/* Internal UI */}
        <div
          className={`transition-opacity duration-700 ease-in-out h-full w-full flex flex-col ${
            showUI ? "opacity-100" : "opacity-0"
          }`}
        >
          {/* Fixed-height header area */}
          <div className="shrink-0">
            <Title />
            <OrinHealthPanel />
            <div className="flex gap-4 mt-[1vh] mb-[0.5vh] font-mono">
              <button
                onClick={() => setActiveTab('maintenance')}
                className={`px-4 py-1 rounded-xl border ${activeTab === 'maintenance' ? 'bg-red-600 text-white' : 'text-red-600 border-red-600'}`}
              >
                MAINTENANCE MISSION
              </button>
              <button
                onClick={() => setActiveTab('navigation')}
                className={`px-4 py-1 rounded-xl border ${activeTab === 'navigation' ? 'bg-red-600 text-white' : 'text-red-600 border-red-600'}`}
              >
                NAVIGATION MISSION
              </button>
              <button
                onClick={() => setActiveTab('astrobio')}
                className={`px-4 py-1 rounded-xl border ${activeTab === 'astrobio' ? 'bg-red-600 text-white' : 'text-red-600 border-red-600'}`}
              >
                ASTROBIO MISSION
              </button>
            </div>
          </div>

          {/* Tab Content — fills all remaining height */}
          <div className="flex-1 min-h-0">

            {/* MAINTENANCE TAB */}
            {activeTab === 'maintenance' && (
              <div className="w-full h-full grid grid-cols-12 gap-[1vh] overflow-hidden">

                {/* LEFT */}
                <div className="col-span-5 h-full flex flex-col gap-[1vh] min-h-0">
                  
                  <div className="flex-3 min-h-0">
                    <ArmVisualizer />
                  </div>

                  <div className="flex-2 min-h-0 grid grid-cols-2 gap-[1vh]">
                    <NetworkStatus />
                    <CameraPanel />
                  </div>

                </div>

                {/* RIGHT */}
                <div className="col-span-7 h-full flex flex-col gap-[1vh] min-h-0">
                  <div className="flex-1 min-h-0">
                    <CameraFeed width="100%" height="100%" feed_name="1" />
                  </div>
                  <div className="flex-1 min-h-0">
                    <CameraFeed width="100%" height="100%" feed_name="2" />
                  </div>
                </div>

              </div>
            )}

            {/* NAVIGATION TAB */}
            {activeTab === 'navigation' && (
              <div className="w-full h-full grid grid-cols-12 grid-rows-2 gap-[1vh] overflow-hidden">

                <div className="col-span-3 min-h-0">
                  <NetworkStatus />
                </div>
                <div className="col-span-3 min-h-0">
                  <RoverInfo />
                </div>
                <div className="col-span-6 row-span-2 min-h-0">
                  <MapPanel />
                </div>
                <div className="col-span-3 min-h-0">
                  <CameraPanel />
                </div>
                <div className="col-span-3 min-h-0">
                  <VisionInfo />
                </div>

              </div>
            )}

            {activeTab === 'astrobio' && (
              <div className="w-full h-full grid grid-cols-[0.8fr_0.6fr_1.0fr] gap-[1vh] overflow-hidden">
                {/* LEFT — AugerVisualizer full height */}
                <div className="h-full min-h-0">
                  <AugerVisualizer />
                </div>

                {/* MIDDLE */}
                <div className="h-full grid grid-cols-1 grid-rows-2 gap-[1vh] min-h-0">
                  <CameraPanel />
                  <NetworkStatus />
                </div>

                {/* RIGHT */}
                <div className="h-full grid grid-cols-1 grid-rows-2 gap-[1vh] min-h-0">
                  <AstrobioPanel />
                  <ArmVisualizer />
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;