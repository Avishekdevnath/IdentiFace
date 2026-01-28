import React, { useState, useEffect } from 'react';
import { 
  LayoutDashboard, 
  UserPlus, 
  Search, 
  Settings, 
  Activity, 
  ShieldCheck, 
  Users, 
  Database, 
  Camera, 
  Upload, 
  Trash2, 
  RefreshCw, 
  ChevronRight, 
  ChevronLeft,
  CheckCircle2,
  AlertCircle,
  X,
  User,
  Minus,
  Square,
  Maximize2,
  Menu,
  Terminal,
  Cpu,
  HardDrive,
  Info
} from 'lucide-react';

/**
 * Main Desktop Software Shell
 */
export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [engineActive, setEngineActive] = useState(true);
  const [logs, setLogs] = useState([
    { id: 1, time: '10:00:05', type: 'system', message: 'Kernel initialized. GPU acceleration enabled.' },
    { id: 2, time: '10:05:12', type: 'success', message: 'Local vector database indexed (1,284 nodes).' },
  ]);

  const addLog = (message, type = 'info') => {
    const time = new Date().toLocaleTimeString([], { hour12: false });
    setLogs(prev => [{ id: Date.now(), time, type, message }, ...prev].slice(0, 100));
  };

  return (
    <div className="flex flex-col h-screen bg-[#1E1E1E] text-[#CCCCCC] font-sans overflow-hidden select-none border border-[#333333]">
      
      {/* 1. NATIVE TITLE BAR (Desktop Software Level) */}
      <header className="h-8 bg-[#323233] flex items-center justify-between px-3 drag-region shrink-0 border-b border-[#252526]">
        <div className="flex items-center gap-2">
          <ShieldCheck size={14} className="text-indigo-400" />
          <span className="text-[11px] font-medium text-[#969696]">IdentiFace Core v2.4.0 — {activeTab.toUpperCase()}</span>
        </div>
        
        {/* Menu Bar (Desktop Pattern) */}
        <div className="flex items-center gap-4 text-[11px] text-[#969696] ml-6 no-drag">
          <span className="hover:text-white cursor-pointer px-1">File</span>
          <span className="hover:text-white cursor-pointer px-1">Edit</span>
          <span className="hover:text-white cursor-pointer px-1">Engine</span>
          <span className="hover:text-white cursor-pointer px-1">Database</span>
          <span className="hover:text-white cursor-pointer px-1">Help</span>
        </div>

        {/* Window Controls */}
        <div className="flex items-center h-full no-drag">
          <div className="h-full px-3 flex items-center hover:bg-white/5 cursor-default transition-colors">
            <Minus size={14} />
          </div>
          <div className="h-full px-3 flex items-center hover:bg-white/5 cursor-default transition-colors">
            <Square size={10} />
          </div>
          <div className="h-full px-3 flex items-center hover:bg-[#E81123] hover:text-white cursor-default transition-colors">
            <X size={14} />
          </div>
        </div>
      </header>

      <div className="flex flex-1 overflow-hidden">
        
        {/* 2. ACTIVITY BAR (Compact Sidebar) */}
        <aside className="w-12 bg-[#333333] flex flex-col items-center py-4 gap-4 shrink-0 border-r border-[#252526]">
          <ActivityIcon icon={<LayoutDashboard size={20}/>} active={activeTab === 'dashboard'} onClick={() => setActiveTab('dashboard')} tooltip="Dashboard" />
          <ActivityIcon icon={<UserPlus size={20}/>} active={activeTab === 'register'} onClick={() => setActiveTab('register')} tooltip="Registration" />
          <ActivityIcon icon={<Search size={20}/>} active={activeTab === 'identify'} onClick={() => setActiveTab('identify')} tooltip="Identification" />
          <ActivityIcon icon={<Database size={20}/>} active={activeTab === 'manage'} onClick={() => setActiveTab('manage')} tooltip="Management" />
          <div className="mt-auto flex flex-col gap-4">
             <ActivityIcon icon={<Settings size={20}/>} active={false} onClick={() => {}} tooltip="Settings" />
          </div>
        </aside>

        {/* 3. MAIN WORKSPACE */}
        <main className="flex-1 bg-[#1E1E1E] flex flex-col overflow-hidden">
          <div className="flex-1 overflow-y-auto p-4 custom-scrollbar">
            {activeTab === 'dashboard' && <DashboardView logs={logs} />}
            {activeTab === 'register' && <RegisterView onComplete={(name) => addLog(`Subject '${name}' committed to storage.`, 'success')} />}
            {activeTab === 'identify' && <IdentifyView onResult={(res) => addLog(res)} />}
            {activeTab === 'manage' && <ManageView onClear={() => addLog('Storage volume cleared.', 'warning')} />}
          </div>
        </main>
      </div>

      {/* 4. STATUS BAR (Desktop Utility Pattern) */}
      <footer className="h-6 bg-[#007ACC] text-white flex items-center justify-between px-3 text-[10px] font-medium shrink-0">
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-1.5 hover:bg-white/10 px-1 cursor-pointer">
            <Cpu size={12} />
            <span>GPU: READY (4.2GB FREE)</span>
          </div>
          <div className="flex items-center gap-1.5 hover:bg-white/10 px-1 cursor-pointer">
            <Activity size={12} />
            <span>ENGINE: {engineActive ? 'ONLINE' : 'STOPPED'}</span>
          </div>
        </div>
        <div className="flex items-center gap-4">
          <div className="flex items-center gap-1.5 hover:bg-white/10 px-1 cursor-pointer uppercase">
            <span>UTF-8</span>
          </div>
          <div className="flex items-center gap-1.5 hover:bg-white/10 px-1 cursor-pointer">
            <CheckCircle2 size={12} />
            <span>SYCHRONIZED</span>
          </div>
        </div>
      </footer>
    </div>
  );
}

/**
 * Dashboard Component
 */
function DashboardView({ logs }) {
  return (
    <div className="max-w-6xl mx-auto space-y-4 animate-in fade-in duration-300">
      <div className="flex items-center justify-between border-b border-[#333333] pb-2">
        <h2 className="text-[11px] font-bold uppercase tracking-wider text-[#858585]">Control Center / Overview</h2>
        <button className="text-[10px] bg-[#3C3C3C] hover:bg-[#4A4A4A] border border-[#454545] px-2 py-0.5 rounded flex items-center gap-1 transition-colors">
          <RefreshCw size={10}/> Reload Stats
        </button>
      </div>

      <div className="grid grid-cols-3 gap-3">
        <MetricBox label="Registered Nodes" value="1,284" subValue="+12 total since startup" />
        <MetricBox label="Engine Latency" value="42ms" subValue="Real-time performance" />
        <MetricBox label="Memory Usage" value="1.4 GB" subValue="32% of VRAM dedicated" />
      </div>

      <div className="grid grid-cols-4 gap-3">
        {/* Terminal/Log Panel */}
        <div className="col-span-3 bg-[#252526] rounded border border-[#333333] flex flex-col h-[400px]">
          <div className="flex items-center gap-2 px-3 py-1.5 bg-[#2D2D2D] border-b border-[#333333]">
            <Terminal size={12} className="text-indigo-400" />
            <span className="text-[10px] font-bold text-[#969696] uppercase">Integrated Terminal / System Logs</span>
          </div>
          <div className="p-3 overflow-y-auto font-mono text-[11px] space-y-1 custom-scrollbar">
            {logs.map(log => (
              <div key={log.id} className="flex gap-4 opacity-80 hover:opacity-100 transition-opacity">
                <span className="text-[#569CD6] shrink-0">[{log.time}]</span>
                <span className={`
                  ${log.type === 'success' ? 'text-[#B5CEA8]' : ''}
                  ${log.type === 'warning' ? 'text-[#D7BA7D]' : ''}
                  ${log.type === 'error' ? 'text-[#F44747]' : ''}
                  ${log.type === 'system' ? 'text-[#4EC9B0]' : 'text-[#D4D4D4]'}
                `}>
                  <span className="font-bold opacity-60 mr-2">LOG::{log.type.toUpperCase()}</span>
                  {log.message}
                </span>
              </div>
            ))}
          </div>
        </div>

        {/* Engine Monitor */}
        <div className="space-y-3">
          <div className="bg-[#252526] border border-[#333333] rounded p-3">
            <h4 className="text-[10px] font-bold text-[#858585] uppercase mb-3 flex items-center gap-2">
              <Cpu size={12}/> Resource Monitor
            </h4>
            <div className="space-y-4">
              <ResourceBar label="Neural Engine" pct={75} color="bg-indigo-500" />
              <ResourceBar label="Face Detect (MTCNN)" pct={12} color="bg-emerald-500" />
              <ResourceBar label="VRAM Allocation" pct={45} color="bg-amber-500" />
            </div>
          </div>
          <div className="bg-[#2D2D2D] border border-[#454545] rounded p-3 text-center group cursor-pointer hover:border-indigo-500/50 transition-all">
            <h4 className="text-[10px] font-bold text-indigo-400 mb-1">RUN OPTIMIZATION</h4>
            <p className="text-[9px] text-[#858585]">Defragment vector index</p>
          </div>
        </div>
      </div>
    </div>
  );
}

/**
 * Identify View (Industrial HUD Pattern)
 */
function IdentifyView({ onResult }) {
  const [isScanning, setIsScanning] = useState(false);
  const [match, setMatch] = useState(null);

  const startScan = () => {
    setIsScanning(true);
    setMatch(null);
    setTimeout(() => {
      const result = { name: "Dr. Julian Thorne", confidence: 0.984, id: "jt_001", role: "Researcher" };
      setMatch(result);
      onResult(`Recognized ${result.name} (Conf: 98.4%)`, 'success');
    }, 1500);
  };

  return (
    <div className="h-full flex flex-col space-y-4 animate-in fade-in duration-300">
      <div className="flex items-center justify-between border-b border-[#333333] pb-2">
        <h2 className="text-[11px] font-bold uppercase tracking-wider text-[#858585]">Scanner / Real-Time Biometrics</h2>
        <div className="flex gap-2">
          <button 
            onClick={() => { setIsScanning(false); setMatch(null); }}
            className={`px-3 py-1 rounded text-[10px] font-bold border transition-colors ${!isScanning ? 'opacity-30 cursor-not-allowed' : 'bg-[#3C3C3C] border-[#454545] hover:bg-rose-900/20'}`}>
            ABORT
          </button>
          <button 
            onClick={startScan}
            disabled={isScanning}
            className={`px-4 py-1 rounded text-[10px] font-bold transition-all ${isScanning ? 'bg-[#333333] text-[#858585]' : 'bg-[#007ACC] text-white hover:bg-[#005A9E] shadow-lg shadow-indigo-500/10'}`}>
            INITIALIZE SCANNER
          </button>
        </div>
      </div>

      <div className="flex-1 grid grid-cols-4 gap-4">
        {/* Main Viewport */}
        <div className="col-span-3 bg-black rounded border border-[#333333] relative group overflow-hidden">
          <div className="absolute inset-0 bg-gradient-to-br from-indigo-500/5 to-transparent"></div>
          
          {isScanning && (
            <div className="absolute inset-0 z-10 pointer-events-none">
              <div className="absolute top-4 left-4 flex flex-col gap-1">
                <div className="bg-black/60 border border-emerald-500/30 px-2 py-0.5 rounded text-[9px] font-mono text-emerald-400 flex items-center gap-2">
                   <div className="w-1.5 h-1.5 bg-emerald-500 rounded-full animate-pulse" />
                   LIVE STREAM: 1920x1080@60FPS
                </div>
              </div>
              <div className="absolute top-0 left-0 w-full h-px bg-indigo-500/80 shadow-[0_0_15px_rgba(99,102,241,1)] animate-scan"></div>

              {match && (
                <div className="absolute top-1/4 left-[40%] w-[20%] h-[35%]">
                  <div className="absolute inset-0 border border-emerald-500/80 rounded-lg shadow-[0_0_20px_rgba(16,185,129,0.2)] animate-pulse" />
                  <div className="absolute -top-7 left-0 flex flex-col">
                    <span className="bg-emerald-600 text-white text-[9px] font-bold px-1.5 py-0.5 rounded">MATCH::{match.name}</span>
                    <span className="bg-black/80 text-emerald-400 text-[8px] font-mono px-1 font-bold">CONF::{(match.confidence*100).toFixed(1)}%</span>
                  </div>
                </div>
              )}
            </div>
          )}

          {!isScanning && (
             <div className="h-full flex flex-col items-center justify-center opacity-20">
                <Camera size={48} />
                <span className="text-[10px] font-bold uppercase mt-2">No Input Device Active</span>
             </div>
          )}
        </div>

        {/* Sidebar Data */}
        <div className="space-y-3">
          <div className="bg-[#252526] border border-[#333333] p-3 rounded">
            <h4 className="text-[9px] font-bold text-[#858585] uppercase mb-2">Subject Metrics</h4>
            <div className="space-y-1.5">
              <MetaRow label="Confidence" value={match ? '98.4%' : '---'} active={!!match} />
              <MetaRow label="FaceID" value={match ? match.id : '---'} active={!!match} />
              <MetaRow label="Role" value={match ? match.role : '---'} active={!!match} />
              <MetaRow label="Processing" value="18ms" active />
            </div>
          </div>

          {match && (
             <div className="bg-emerald-900/20 border border-emerald-500/30 p-3 rounded animate-in slide-in-from-right-2">
               <div className="flex items-center gap-3 mb-3">
                 <div className="w-10 h-10 bg-[#333333] rounded border border-[#454545] flex items-center justify-center text-[#858585]">
                   <User size={20}/>
                 </div>
                 <div>
                   <p className="text-[11px] font-bold text-[#D4D4D4]">{match.name}</p>
                   <p className="text-[9px] text-emerald-400 font-bold uppercase tracking-wider">{match.role}</p>
                 </div>
               </div>
               <button className="w-full py-1.5 bg-[#3C3C3C] hover:bg-[#4A4A4A] border border-[#454545] text-[10px] font-bold transition-colors">
                 OPEN NODE FILE
               </button>
             </div>
          )}
        </div>
      </div>
    </div>
  );
}

/**
 * Register Component (Form-Dense Pattern)
 */
function RegisterView({ onComplete }) {
  const [step, setStep] = useState(1);
  const [name, setName] = useState("");

  const handleComplete = () => {
    onComplete(name);
    setStep(1);
    setName("");
  };

  return (
    <div className="max-w-3xl mx-auto space-y-4 animate-in fade-in duration-300">
      <div className="flex items-center justify-between border-b border-[#333333] pb-2">
        <h2 className="text-[11px] font-bold uppercase tracking-wider text-[#858585]">Engine / Subject Ingestion Wizard</h2>
        <span className="text-[10px] text-[#969696]">Step {step} of 3</span>
      </div>

      <div className="bg-[#252526] border border-[#333333] rounded-md overflow-hidden">
        <div className="p-6">
          {step === 1 && (
            <div className="space-y-4 max-w-md mx-auto py-4 animate-in slide-in-from-right-2">
              <h3 className="text-[12px] font-bold text-[#D4D4D4]">I. PRIMARY SUBJECT METADATA</h3>
              <div className="space-y-4">
                <div className="space-y-1.5">
                  <label className="text-[10px] font-bold text-[#858585] uppercase tracking-wider">Full Identification String</label>
                  <input 
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    className="w-full bg-[#3C3C3C] border border-[#454545] p-2 text-[12px] text-white outline-none focus:border-indigo-500 rounded" 
                    placeholder="e.g. Sterling, Marcus A."
                  />
                </div>
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-1.5">
                    <label className="text-[10px] font-bold text-[#858585] uppercase tracking-wider">Organization/Unit</label>
                    <input className="w-full bg-[#3C3C3C] border border-[#454545] p-2 text-[12px] text-white outline-none focus:border-indigo-500 rounded" placeholder="Research Division"/>
                  </div>
                  <div className="space-y-1.5">
                    <label className="text-[10px] font-bold text-[#858585] uppercase tracking-wider">Clearance Level</label>
                    <select className="w-full bg-[#3C3C3C] border border-[#454545] p-2 text-[12px] text-[#D4D4D4] outline-none focus:border-indigo-500 rounded">
                      <option>Level 1 (Standard)</option>
                      <option>Level 2 (Internal)</option>
                      <option>Level 3 (Secure)</option>
                    </select>
                  </div>
                </div>
              </div>
            </div>
          )}

          {step === 2 && (
            <div className="flex flex-col items-center gap-6 animate-in slide-in-from-right-2 py-4">
               <h3 className="text-[12px] font-bold text-[#D4D4D4] uppercase">II. BIOMETRIC VECTOR SAMPLING</h3>
               <div className="w-[400px] h-[220px] bg-black border border-[#454545] rounded flex items-center justify-center relative">
                 <div className="absolute top-4 left-4 border-l border-t border-indigo-500/50 w-4 h-4" />
                 <div className="absolute top-4 right-4 border-r border-t border-indigo-500/50 w-4 h-4" />
                 <div className="absolute bottom-4 left-4 border-l border-b border-indigo-500/50 w-4 h-4" />
                 <div className="absolute bottom-4 right-4 border-r border-b border-indigo-500/50 w-4 h-4" />
                 <Camera size={40} className="text-[#333333]" />
                 <span className="text-[9px] font-bold text-indigo-400 absolute bottom-6 uppercase tracking-widest">Awaiting Peripheral Stream</span>
               </div>
               <div className="flex gap-2">
                 <button className="px-6 py-2 bg-indigo-600 hover:bg-indigo-700 text-white text-[11px] font-bold rounded transition-colors">START CAPTURE</button>
                 <button className="px-6 py-2 bg-[#3C3C3C] hover:bg-[#4A4A4A] border border-[#454545] text-[11px] font-bold rounded transition-colors">RESET</button>
               </div>
            </div>
          )}

          {step === 3 && (
            <div className="animate-in slide-in-from-right-2 py-4 max-w-md mx-auto space-y-4">
               <h3 className="text-[12px] font-bold text-[#D4D4D4] uppercase">III. REVIEW & COMMIT</h3>
               <div className="bg-[#2D2D2D] p-4 rounded border border-[#333333] space-y-3">
                  <div className="flex justify-between border-b border-[#333333] pb-2">
                    <span className="text-[10px] font-bold text-[#858585]">SUBJECT NAME</span>
                    <span className="text-[11px] font-bold">{name || 'UNDEFINED'}</span>
                  </div>
                  <div className="flex justify-between border-b border-[#333333] pb-2">
                    <span className="text-[10px] font-bold text-[#858585]">SAMPLING QUALITY</span>
                    <span className="text-[11px] font-bold text-emerald-500">OPTIMAL (100%)</span>
                  </div>
                  <div className="flex justify-between border-b border-[#333333] pb-2">
                    <span className="text-[10px] font-bold text-[#858585]">DATABASE INDEX</span>
                    <span className="text-[11px] font-mono">0x4F129B_A</span>
                  </div>
               </div>
            </div>
          )}
        </div>

        <div className="bg-[#2D2D2D] px-6 py-3 border-t border-[#333333] flex justify-between">
          <button 
            disabled={step === 1}
            onClick={() => setStep(step - 1)}
            className="flex items-center gap-1 px-3 py-1 text-[11px] font-bold text-[#969696] hover:text-white disabled:opacity-0 transition-all">
            <ChevronLeft size={14}/> PREVIOUS
          </button>
          <button 
            disabled={step === 1 && !name}
            onClick={() => step === 3 ? handleComplete() : setStep(step + 1)}
            className="flex items-center gap-1 px-5 py-1.5 bg-[#007ACC] hover:bg-[#005A9E] text-white text-[11px] font-bold rounded transition-all shadow-lg shadow-indigo-500/10">
            {step === 3 ? 'COMMIT TO VOLUME' : 'CONTINUE'}
            {step < 3 && <ChevronRight size={14}/>}
          </button>
        </div>
      </div>
    </div>
  );
}

/**
 * Management Table
 */
function ManageView({ onClear }) {
    const [people] = useState([
        { id: "jt_001", name: "Dr. Julian Thorne", role: "Principal Scientist", date: "2024.01.12", size: "1.2 MB" },
        { id: "ms_042", name: "Marcus Sterling", role: "Security Ops", date: "2024.01.15", size: "854 KB" },
        { id: "as_088", name: "Alice Vance", role: "Researcher", date: "2024.02.01", size: "1.4 MB" },
    ]);

    return (
        <div className="max-w-6xl mx-auto space-y-4 animate-in fade-in duration-300">
            <div className="flex items-center justify-between border-b border-[#333333] pb-2">
              <h2 className="text-[11px] font-bold uppercase tracking-wider text-[#858585]">Database / Registered Subjects Volume</h2>
              <div className="flex gap-2">
                  <button 
                      onClick={() => { if(window.confirm('IRREVERSIBLE: Delete entire subject index?')) onClear(); }}
                      className="flex items-center gap-1.5 px-3 py-1 bg-rose-900/10 border border-rose-900/30 text-rose-500 rounded text-[10px] font-bold hover:bg-rose-900/20 transition-all">
                      <Trash2 size={12}/> WIPE STORAGE
                  </button>
                  <button className="flex items-center gap-1.5 px-3 py-1 bg-[#007ACC] text-white rounded text-[10px] font-bold hover:bg-[#005A9E] transition-all shadow-lg shadow-indigo-500/10">
                      <Upload size={12}/> IMPORT ARCHIVE
                  </button>
              </div>
            </div>

            <div className="bg-[#252526] border border-[#333333] rounded-sm overflow-hidden shadow-2xl">
                <table className="w-full text-left text-[11px] border-collapse">
                    <thead className="bg-[#333333] sticky top-0 border-b border-[#454545]">
                        <tr>
                            <th className="px-4 py-2 text-[#969696] font-bold uppercase">Object ID</th>
                            <th className="px-4 py-2 text-[#969696] font-bold uppercase">Identifier Name</th>
                            <th className="px-4 py-2 text-[#969696] font-bold uppercase">Assigned Unit</th>
                            <th className="px-4 py-2 text-[#969696] font-bold uppercase text-center">Data Vol</th>
                            <th className="px-4 py-2 text-[#969696] font-bold uppercase text-right">Registered</th>
                        </tr>
                    </thead>
                    <tbody className="divide-y divide-[#333333]">
                        {people.map(person => (
                            <tr key={person.id} className="hover:bg-[#2A2D2E] transition-colors cursor-default group">
                                <td className="px-4 py-2.5 font-mono text-indigo-400">{person.id}</td>
                                <td className="px-4 py-2.5 font-bold text-[#D4D4D4]">{person.name}</td>
                                <td className="px-4 py-2.5 text-[#858585]">{person.role}</td>
                                <td className="px-4 py-2.5 text-center">
                                    <span className="bg-[#1E1E1E] border border-[#454545] px-2 py-0.5 rounded text-[10px] text-[#969696] group-hover:border-indigo-500/30 group-hover:text-indigo-300 transition-colors">{person.size}</span>
                                </td>
                                <td className="px-4 py-2.5 text-right text-[#858585] font-mono">{person.date}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>
        </div>
    );
}

/**
 * Technical Dashboard UI Helpers
 */

function ActivityIcon({ icon, active, onClick, tooltip }) {
  return (
    <div 
      title={tooltip}
      onClick={onClick}
      className={`relative w-full flex justify-center py-2.5 cursor-pointer transition-all border-l-2
        ${active ? 'text-white border-white bg-white/5' : 'text-[#858585] border-transparent hover:text-white hover:bg-white/5'}`}>
      {icon}
    </div>
  );
}

function MetricBox({ label, value, subValue }) {
  return (
    <div className="bg-[#252526] border border-[#333333] p-4 rounded shadow-sm hover:border-[#454545] transition-colors">
      <p className="text-[9px] font-bold text-[#858585] uppercase tracking-[0.2em] mb-1">{label}</p>
      <p className="text-2xl font-bold text-white tracking-tight leading-none">{value}</p>
      <p className="text-[9px] font-bold text-emerald-500 mt-2">{subValue}</p>
    </div>
  );
}

function ResourceBar({ label, pct, color }) {
  return (
    <div className="space-y-1.5">
      <div className="flex justify-between text-[9px] font-bold uppercase tracking-wider text-[#969696]">
        <span>{label}</span>
        <span>{pct}%</span>
      </div>
      <div className="h-1 bg-black rounded-full overflow-hidden">
        <div className={`h-full ${color} transition-all duration-1000`} style={{ width: `${pct}%` }} />
      </div>
    </div>
  );
}

function MetaRow({ label, value, active }) {
    return (
        <div className="flex justify-between items-center py-0.5">
            <span className="text-[9px] font-bold text-[#858585] uppercase tracking-wider">{label}</span>
            <span className={`text-[10px] font-mono font-bold ${active ? 'text-indigo-400' : 'text-[#333333]'}`}>{value}</span>
        </div>
    );
}