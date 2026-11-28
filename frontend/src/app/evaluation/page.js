'use client';
import { useState, useEffect } from 'react';
import AppLayout from '@/components/layout/AppLayout';
import { api } from '@/lib/api';
import {
  RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend,
} from 'recharts';

const CRITERIA = ['price', 'quality', 'delivery', 'reliability', 'experience', 'compliance', 'sustainability'];
const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'];

export default function EvaluationPage() {
  const [suppliers, setSuppliers] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [rankings, setRankings] = useState([]);
  const [predictions, setPredictions] = useState({});
  const [weights, setWeights] = useState({
    price: 0.20, quality: 0.20, delivery: 0.15, reliability: 0.15,
    experience: 0.10, compliance: 0.10, sustainability: 0.10,
  });
  const [evaluations, setEvaluations] = useState([]);
  const [showEvalForm, setShowEvalForm] = useState(false);
  const [evalForm, setEvalForm] = useState({
    supplier_id: '', price_score: 5, quality_score: 5, delivery_score: 5,
    reliability_score: 5, experience_score: 5, compliance_score: 5, sustainability_score: 5,
  });

  useEffect(() => {
    api.get('/api/suppliers/').then(setSuppliers).catch(console.error);
    api.get('/api/evaluation/').then(setEvaluations).catch(console.error);
  }, []);

  const toggleSupplier = (id) => {
    setSelectedIds(prev => prev.includes(id) ? prev.filter(x => x !== id) : [...prev, id]);
  };

  const runRanking = async () => {
    if (selectedIds.length < 2) return alert('Select at least 2 suppliers');
    const data = await api.post('/api/evaluation/rank', { supplier_ids: selectedIds, weights });
    setRankings(data);
    for (const s of selectedIds) {
      try {
        const p = await api.get(`/api/evaluation/predict/${s}`);
        setPredictions(prev => ({ ...prev, [s]: p }));
      } catch {}
    }
  };

  const runWhatIf = async () => {
    if (selectedIds.length < 2) return alert('Select at least 2 suppliers');
    const data = await api.post('/api/evaluation/what-if', { supplier_ids: selectedIds, weights });
    setRankings(data);
  };

  const handleEvaluate = async (e) => {
    e.preventDefault();
    const data = { ...evalForm, supplier_id: parseInt(evalForm.supplier_id) };
    CRITERIA.forEach(c => data[`${c}_score`] = parseFloat(data[`${c}_score`]));
    await api.post('/api/evaluation/', data);
    setShowEvalForm(false);
    api.get('/api/evaluation/').then(setEvaluations).catch(console.error);
  };

  const radarData = rankings.length > 0
    ? CRITERIA.map(c => {
        const point = { criteria: c.charAt(0).toUpperCase() + c.slice(1) };
        rankings.forEach(r => {
          const evals = evaluations.filter(e => e.supplier_id === r.supplier_id);
          if (evals.length > 0) {
            point[r.supplier_name] = evals.reduce((sum, e) => sum + e[`${c}_score`], 0) / evals.length;
          }
        });
        return point;
      })
    : [];

  return (
    <AppLayout>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Supplier Evaluation & AI Ranking</h1>
        <p className="text-gray-500">AHP + TOPSIS ranking, ML predictions, and what-if analysis</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Supplier Selection */}
        <div className="bg-white rounded-xl shadow p-4">
          <div className="flex items-center justify-between mb-3">
            <h3 className="font-semibold text-sm">Select Suppliers</h3>
            <button onClick={() => setShowEvalForm(!showEvalForm)}
              className="text-xs px-2 py-1 bg-blue-600 text-white rounded">+ Evaluate</button>
          </div>
          <div className="space-y-1 max-h-80 overflow-y-auto">
            {suppliers.map(s => (
              <label key={s.id} className="flex items-center gap-2 p-2 rounded hover:bg-gray-50 cursor-pointer text-sm">
                <input type="checkbox" checked={selectedIds.includes(s.id)}
                  onChange={() => toggleSupplier(s.id)} className="rounded" />
                <span>{s.name}</span>
                <span className={`ml-auto px-1.5 py-0.5 rounded text-xs ${
                  s.risk_level === 'low' ? 'bg-green-100 text-green-700' :
                  s.risk_level === 'medium' ? 'bg-yellow-100 text-yellow-700' : 'bg-red-100 text-red-700'
                }`}>{s.risk_level}</span>
              </label>
            ))}
          </div>
          <div className="mt-4 space-y-2">
            <button onClick={runRanking} className="w-full py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700">
              Run AI Ranking
            </button>
            <button onClick={runWhatIf} className="w-full py-2 bg-purple-600 text-white rounded-lg text-sm hover:bg-purple-700">
              What-If Analysis
            </button>
          </div>
        </div>

        {/* Main Area */}
        <div className="lg:col-span-3 space-y-6">
          {/* Weight Sliders */}
          <div className="bg-white rounded-xl shadow p-6">
            <h3 className="font-semibold mb-4">Evaluation Weights (What-If Analysis)</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
              {CRITERIA.map(c => (
                <div key={c}>
                  <label className="text-xs text-gray-500 capitalize">{c}: {(weights[c] * 100).toFixed(0)}%</label>
                  <input type="range" min="0" max="0.5" step="0.01" value={weights[c]}
                    onChange={e => setWeights({...weights, [c]: parseFloat(e.target.value)})}
                    className="w-full" />
                </div>
              ))}
            </div>
          </div>

          {/* Evaluation Form */}
          {showEvalForm && (
            <div className="bg-white rounded-xl shadow p-6">
              <h3 className="font-semibold mb-4">Evaluate Supplier</h3>
              <form onSubmit={handleEvaluate} className="space-y-4">
                <select required value={evalForm.supplier_id} onChange={e => setEvalForm({...evalForm, supplier_id: e.target.value})}
                  className="w-full px-4 py-2 border rounded-lg">
                  <option value="">Select Supplier *</option>
                  {suppliers.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
                </select>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  {CRITERIA.map(c => (
                    <div key={c}>
                      <label className="text-xs text-gray-500 capitalize">{c} (1-10)</label>
                      <input type="number" min="1" max="10" step="0.5" value={evalForm[`${c}_score`]}
                        onChange={e => setEvalForm({...evalForm, [`${c}_score`]: e.target.value})}
                        className="w-full px-3 py-2 border rounded-lg" />
                    </div>
                  ))}
                </div>
                <div className="flex gap-3">
                  <button type="submit" className="px-6 py-2 bg-blue-600 text-white rounded-lg">Submit</button>
                  <button type="button" onClick={() => setShowEvalForm(false)} className="px-6 py-2 bg-gray-200 rounded-lg">Cancel</button>
                </div>
              </form>
            </div>
          )}

          {/* Rankings */}
          {rankings.length > 0 && (
            <>
              <div className="bg-white rounded-xl shadow p-6">
                <h3 className="font-semibold mb-4">AI Ranking Results</h3>
                <div className="space-y-3">
                  {rankings.map(r => (
                    <div key={r.supplier_id} className={`p-4 rounded-lg border-l-4 ${
                      r.rank === 1 ? 'border-yellow-400 bg-yellow-50' :
                      r.rank === 2 ? 'border-gray-400 bg-gray-50' :
                      r.rank === 3 ? 'border-amber-600 bg-amber-50' : 'border-gray-200 bg-white'
                    }`}>
                      <div className="flex items-center justify-between">
                        <div>
                          <span className="text-2xl font-bold mr-3">#{r.rank}</span>
                          <span className="font-semibold text-lg">{r.supplier_name}</span>
                        </div>
                        <div className="text-right">
                          <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                            r.risk_level === 'low' ? 'bg-green-100 text-green-700' :
                            r.risk_level === 'medium' ? 'bg-yellow-100 text-yellow-700' : 'bg-red-100 text-red-700'
                          }`}>{r.recommendation}</span>
                        </div>
                      </div>
                      <div className="mt-2 flex gap-6 text-sm text-gray-600">
                        <span>AHP: <strong>{r.ahp_score?.toFixed(3)}</strong></span>
                        <span>TOPSIS: <strong>{r.topsis_score?.toFixed(3)}</strong></span>
                        <span>Combined: <strong>{r.combined_score?.toFixed(3)}</strong></span>
                      </div>
                      <p className="text-sm text-gray-500 mt-2">{r.explanation}</p>

                      {/* Prediction */}
                      {predictions[r.supplier_id] && (
                        <div className="mt-3 p-3 bg-blue-50 rounded-lg">
                          <p className="text-xs font-semibold text-blue-700 mb-1">ML Prediction</p>
                          <div className="flex gap-4 text-xs text-blue-600">
                            <span>Reliability: {(predictions[r.supplier_id].predicted_reliability * 100).toFixed(0)}%</span>
                            <span>Delay Risk: {(predictions[r.supplier_id].predicted_delay_risk * 100).toFixed(0)}%</span>
                            <span>Quality Risk: {(predictions[r.supplier_id].predicted_quality_risk * 100).toFixed(0)}%</span>
                          </div>
                          <div className="flex gap-2 mt-1 flex-wrap">
                            {predictions[r.supplier_id].risk_factors?.map((f, i) => (
                              <span key={i} className="text-xs bg-blue-100 text-blue-700 px-2 py-0.5 rounded">{f}</span>
                            ))}
                          </div>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Radar Chart */}
              {radarData.length > 0 && (
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                  <div className="bg-white rounded-xl shadow p-6">
                    <h3 className="font-semibold mb-4">Multi-Criteria Comparison</h3>
                    <ResponsiveContainer width="100%" height={350}>
                      <RadarChart data={radarData}>
                        <PolarGrid />
                        <PolarAngleAxis dataKey="criteria" tick={{ fontSize: 11 }} />
                        <PolarRadiusAxis domain={[0, 10]} />
                        {rankings.slice(0, 5).map((r, i) => (
                          <Radar key={r.supplier_id} name={r.supplier_name} dataKey={r.supplier_name}
                            stroke={COLORS[i]} fill={COLORS[i]} fillOpacity={0.15} />
                        ))}
                        <Legend />
                      </RadarChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="bg-white rounded-xl shadow p-6">
                    <h3 className="font-semibold mb-4">Score Comparison</h3>
                    <ResponsiveContainer width="100%" height={350}>
                      <BarChart data={rankings}>
                        <CartesianGrid strokeDasharray="3 3" />
                        <XAxis dataKey="supplier_name" tick={{ fontSize: 10 }} />
                        <YAxis domain={[0, 1]} />
                        <Tooltip />
                        <Legend />
                        <Bar dataKey="ahp_score" name="AHP" fill="#3b82f6" />
                        <Bar dataKey="topsis_score" name="TOPSIS" fill="#10b981" />
                        <Bar dataKey="combined_score" name="Combined" fill="#f59e0b" />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </AppLayout>
  );
}
