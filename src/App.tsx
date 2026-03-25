/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useState, useRef } from "react";
import { Upload, FileVideo, Users, Play, AlertCircle, CheckCircle2, RefreshCw, X } from "lucide-react";
import { motion, AnimatePresence } from "motion/react";

// Types for the API response
interface ProcessResponse {
  final_output: string;
  max_simultaneous_people: number;
  raw_unique_track_ids: number;
  annotated_video_path: string;
  annotated_video_url: string;
}

export default function App() {
  const [file, setFile] = useState<File | null>(null);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ProcessResponse | null>(null);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  // Hardcoded API URL as requested (hidden from UI)
  const API_URL = "http://127.0.0.1:8000/process-video";

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setFile(e.target.files[0]);
      setError(null);
      setResult(null);
    }
  };

  const handleUpload = async () => {
    if (!file) return;

    setLoading(true);
    setError(null);
    setResult(null);

    const formData = new FormData();
    formData.append("video", file);

    try {
      const response = await fetch(API_URL, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error(`Server error: ${response.statusText}`);
      }

      const data: ProcessResponse = await response.json();
      setResult(data);
    } catch (err) {
      console.error("Upload failed:", err);
      setError("Failed to process video. Please ensure the backend is running and CORS is enabled.");
    } finally {
      setLoading(false);
    }
  };

  const clearInput = () => {
    setFile(null);
    setError(null);
    setResult(null);
    if (fileInputRef.current) fileInputRef.current.value = "";
  };

  return (
    <div className="min-h-screen bg-[#09090b] text-zinc-100 font-sans selection:bg-blue-500/30">
      {/* Header */}
      <header className="border-b border-zinc-800 bg-zinc-950/50 backdrop-blur-xl sticky top-0 z-10">
        <div className="max-w-6xl mx-auto px-6 py-5 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-blue-600 rounded-xl flex items-center justify-center text-white shadow-lg shadow-blue-900/20">
              <Users size={22} />
            </div>
            <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-white to-zinc-400 bg-clip-text text-transparent">VisionCount AI</h1>
          </div>
          <div className="flex items-center gap-4">
             <div className="flex items-center gap-2 px-3 py-1.5 bg-zinc-900 rounded-full text-[10px] font-bold text-zinc-500 border border-zinc-800 uppercase tracking-widest">
                <div className="w-1.5 h-1.5 bg-green-500 rounded-full animate-pulse" />
                System Active
             </div>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-16">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-16 items-start">
          
          {/* Left Column: Controls */}
          <div className="lg:col-span-5 space-y-10">
            <section>
              <motion.div
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
              >
                <h2 className="text-4xl md:text-5xl font-black mb-6 leading-[1.1] tracking-tight">
                  Count People with <br/>
                  <span className="text-blue-500">Neural Vision</span>
                </h2>
                <p className="text-zinc-400 text-lg leading-relaxed max-w-md">
                  Upload high-resolution footage for precise crowd analysis and real-time tracking.
                </p>
              </motion.div>
            </section>

            <div className="space-y-6">
              <div 
                className={`relative border-2 border-dashed rounded-[2.5rem] p-10 transition-all flex flex-col items-center justify-center text-center gap-6 group
                  ${file ? 'border-blue-500/50 bg-blue-500/5' : 'border-zinc-800 bg-zinc-900/50 hover:border-zinc-700 hover:bg-zinc-900'}`}
                onDragOver={(e) => e.preventDefault()}
                onDrop={(e) => {
                  e.preventDefault();
                  if (e.dataTransfer.files && e.dataTransfer.files[0]) {
                    setFile(e.dataTransfer.files[0]);
                  }
                }}
              >
                <input 
                  type="file" 
                  accept="video/*" 
                  onChange={handleFileChange} 
                  className="hidden" 
                  ref={fileInputRef}
                />
                
                <div className={`w-20 h-20 rounded-3xl flex items-center justify-center transition-all duration-500
                  ${file ? 'bg-blue-600 text-white scale-110 shadow-2xl shadow-blue-600/20' : 'bg-zinc-800 text-zinc-500 group-hover:scale-105'}`}>
                  {file ? <FileVideo size={40} /> : <Upload size={40} />}
                </div>

                <div className="space-y-2">
                  <h3 className="font-bold text-xl text-zinc-200">
                    {file ? file.name : "Select Video Source"}
                  </h3>
                  <p className="text-zinc-500 text-sm">
                    {file ? `${(file.size / (1024 * 1024)).toFixed(2)} MB` : "MP4, AVI, or MOV formats supported"}
                  </p>
                </div>

                {!file && (
                  <button 
                    onClick={() => fileInputRef.current?.click()}
                    className="px-8 py-3 bg-zinc-800 border border-zinc-700 rounded-full text-sm font-bold hover:bg-zinc-700 transition-all active:scale-95"
                  >
                    Browse Local Files
                  </button>
                )}

                {file && (
                  <button 
                    onClick={clearInput}
                    className="absolute top-6 right-6 p-2 text-zinc-500 hover:text-white hover:bg-white/10 rounded-full transition-all"
                    title="Clear Selection"
                  >
                    <X size={20} />
                  </button>
                )}
              </div>

              {/* Action Buttons */}
              <div className="flex flex-col sm:flex-row gap-4">
                <button 
                  disabled={!file || loading}
                  onClick={handleUpload}
                  className={`flex-1 h-14 rounded-2xl font-black text-lg flex items-center justify-center gap-3 transition-all active:scale-[0.98]
                    ${!file || loading 
                      ? 'bg-zinc-800 text-zinc-600 cursor-not-allowed' 
                      : 'bg-blue-600 text-white hover:bg-blue-500 shadow-xl shadow-blue-600/20'}`}
                >
                  {loading ? "Processing..." : "Submit Analysis"}
                  {!loading && <Play size={20} fill="currentColor" />}
                </button>
                
                <button 
                  disabled={!file || loading}
                  onClick={clearInput}
                  className={`px-8 h-14 rounded-2xl font-bold border transition-all active:scale-[0.98]
                    ${!file || loading
                      ? 'border-zinc-800 text-zinc-700 cursor-not-allowed'
                      : 'border-zinc-700 text-zinc-300 hover:bg-zinc-800 hover:border-zinc-600'}`}
                >
                  Clear Input
                </button>
              </div>
            </div>

            <AnimatePresence>
              {error && (
                <motion.div 
                  initial={{ opacity: 0, y: 10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  className="p-5 bg-red-500/10 border border-red-500/20 rounded-3xl flex gap-4 items-start text-red-400"
                >
                  <AlertCircle className="shrink-0 mt-1" size={20} />
                  <div className="text-sm">
                    <p className="font-bold mb-1">Processing Error</p>
                    <p className="opacity-80 leading-relaxed">{error}</p>
                  </div>
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Right Column: Display / Loader */}
          <div className="lg:col-span-7">
            <div className="bg-zinc-900/50 rounded-[3rem] border border-zinc-800 shadow-2xl overflow-hidden min-h-[500px] flex flex-col relative">
              
              <AnimatePresence mode="wait">
                {!loading && !result && (
                  <motion.div 
                    key="empty"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="flex-1 flex flex-col items-center justify-center p-12 text-center"
                  >
                    <div className="w-24 h-24 bg-zinc-800/50 rounded-full flex items-center justify-center mb-8 border border-zinc-800">
                      <FileVideo size={40} className="text-zinc-700" />
                    </div>
                    <h3 className="text-2xl font-bold text-zinc-600">Ready for Analysis</h3>
                    <p className="text-zinc-500 max-w-xs mt-3 leading-relaxed">Upload a video and press submit to begin the computer vision processing.</p>
                  </motion.div>
                )}

                {loading && (
                  <motion.div 
                    key="loading"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="flex-1 flex flex-col items-center justify-center p-12 text-center bg-zinc-950/30 backdrop-blur-sm"
                  >
                    <div className="relative w-56 h-56 mb-10">
                      {/* Animated Rings */}
                      <motion.div 
                        animate={{ rotate: 360 }}
                        transition={{ duration: 3, repeat: Infinity, ease: "linear" }}
                        className="absolute inset-0 border-[6px] border-zinc-800 border-t-blue-500 rounded-full"
                      />
                      <motion.div 
                        animate={{ rotate: -360 }}
                        transition={{ duration: 1.5, repeat: Infinity, ease: "linear" }}
                        className="absolute inset-6 border-[6px] border-zinc-800 border-b-blue-400 rounded-full opacity-50"
                      />
                      {/* Center Icon */}
                      <div className="absolute inset-0 flex flex-col items-center justify-center">
                        <motion.div
                          animate={{ scale: [1, 1.15, 1], opacity: [0.5, 1, 0.5] }}
                          transition={{ duration: 2, repeat: Infinity }}
                        >
                          <Users size={56} className="text-blue-500" />
                        </motion.div>
                      </div>
                    </div>
                    
                    <h3 className="text-3xl font-black mb-4 tracking-tight">Waiting for video...</h3>
                    <div className="space-y-2">
                      <p className="text-zinc-400 font-medium text-lg">Processing Computer Vision Model</p>
                      <p className="text-zinc-600 text-sm font-mono uppercase tracking-[0.2em]">Analyzing Frames</p>
                    </div>

                    <div className="mt-12 w-full max-w-sm bg-zinc-800 h-1.5 rounded-full overflow-hidden">
                      <motion.div 
                        initial={{ width: "0%" }}
                        animate={{ width: "100%" }}
                        transition={{ duration: 45, ease: "linear" }}
                        className="h-full bg-gradient-to-r from-blue-600 to-blue-400"
                      />
                    </div>
                  </motion.div>
                )}

                {result && (
                  <motion.div 
                    key="result"
                    initial={{ opacity: 0, scale: 0.98 }}
                    animate={{ opacity: 1, scale: 1 }}
                    className="flex-1 flex flex-col"
                  >
                    {/* Result Header */}
                    <div className="p-10 border-b border-zinc-800 bg-zinc-900/80 flex items-center justify-between">
                      <div>
                        <div className="flex items-center gap-2 text-blue-400 mb-2">
                          <CheckCircle2 size={18} />
                          <span className="text-[10px] font-black uppercase tracking-[0.2em]">Detection Successful</span>
                        </div>
                        <h3 className="text-4xl font-black text-white">
                          {result.final_output}
                        </h3>
                      </div>
                      <div className="text-right">
                        <div className="text-[10px] font-black text-zinc-500 uppercase tracking-[0.2em] mb-2">Peak Count</div>
                        <div className="text-5xl font-black text-blue-500 tabular-nums">{result.max_simultaneous_people}</div>
                      </div>
                    </div>

                    {/* Video Player */}
                    <div className="flex-1 bg-black relative aspect-video flex items-center justify-center overflow-hidden">
                      <video 
                        src={result.annotated_video_url} 
                        controls 
                        autoPlay
                        className="max-h-full w-full object-contain"
                      />
                      <div className="absolute top-6 left-6 px-4 py-2 bg-black/60 backdrop-blur-xl rounded-2xl text-[10px] font-black text-white uppercase tracking-[0.2em] border border-white/10">
                        Annotated Stream
                      </div>
                    </div>

                    {/* Stats Footer */}
                    <div className="p-8 grid grid-cols-2 gap-6 bg-zinc-950/50">
                      <div className="p-6 bg-zinc-900 rounded-3xl border border-zinc-800 shadow-inner">
                        <div className="text-[10px] font-black text-zinc-500 uppercase tracking-[0.2em] mb-2">Total Tracks</div>
                        <div className="text-2xl font-bold text-zinc-200">{result.raw_unique_track_ids}</div>
                      </div>
                      <div className="p-6 bg-zinc-900 rounded-3xl border border-zinc-800 shadow-inner">
                        <div className="text-[10px] font-black text-zinc-500 uppercase tracking-[0.2em] mb-2">Engine Status</div>
                        <div className="text-2xl font-bold text-green-500">Optimized</div>
                      </div>
                    </div>

                    <div className="p-8 flex justify-center border-t border-zinc-800">
                      <button 
                        onClick={clearInput}
                        className="px-8 py-3 bg-white text-black rounded-full text-sm font-black hover:bg-zinc-200 transition-all flex items-center gap-2 active:scale-95"
                      >
                        <RefreshCw size={16} /> New Analysis
                      </button>
                    </div>
                  </motion.div>
                )}
              </AnimatePresence>

            </div>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="max-w-6xl mx-auto px-6 py-16 border-t border-zinc-900 text-center">
        <p className="text-zinc-600 text-sm font-medium tracking-wide uppercase">VisionCount AI Engine v2.4 • Neural Processing Unit</p>
      </footer>
    </div>
  );
}
