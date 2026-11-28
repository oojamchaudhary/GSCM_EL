'use client';
import { useState, useEffect } from 'react';
import AppLayout from '@/components/layout/AppLayout';
import { api } from '@/lib/api';
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend,
  PieChart, Pie, Cell, LineChart, Line, ScatterChart, Scatter, RadarChart, Radar,
  PolarGrid, PolarAngleAxis, PolarRadiusAxis,
} from 'recharts';

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899', '#06b6d4'];

function KpiCard({ title, value, subtitle, color = 'blue' }) {
  const colorMap = {
    blue: 'from-blue-500 to-blue-600',
    green: 'from-green-500 to-green-600',
    amber: 'from-amber-500 to-amber-600',
    purple: 'from-purple-500 to-purple-600',
  };
  return (
    <div className={`bg-gradient-to-r ${colorMap[color]} rounded-xl p-6 text-white shadow-lg`}>
      <p className="text-sm opacity-90">{title}</p>
      <p className="text-3xl font-bold mt-1">{value}</p>
      {subtitle && <p className="text-xs opacity-75 mt-1">{subtitle}</p>}
    </div>
  );
}

export default function DashboardPage() {
  const [stats, setStats] = useState(null);
  const [rankings, setRankings] = useState([]);
  const [riskDist, setRiskDist] = useState([]);
  const [categoryDist, setCategoryDist] = useState([]);
  const [trends, setTrends] = useState([]);
  const [scatter, setScatter] = useState([]);

  useEffect(() => {
    Promise.all([
      api.get('/api/dashboard/stats'),
      api.get('/api/dashboard/supplier-rankings?limit=10'),
      api.get('/api/dashboard/risk-distribution'),
      api.get('/api/dashboard/category-distribution'),
      api.get('/api/dashboard/performance-trends'),
      api.get('/api/dashboard/price-vs-quality'),
    ]).then(([s, r, rd, cd, t, sc]) => {
      setStats(s);
      setRankings(r);
      setRiskDist(rd);
      setCategoryDist(cd);
      setTrends(t);
      setScatter(sc);
    }).catch(console.error);
  }, []);

  if (!stats) {
    return (
      <AppLayout>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600" />
        </div>
      </AppLayout>
    );
  }

  return (
    <AppLayout>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-500 mt-1">AI-powered supplier analytics overview</p>
      </div>

      {/* KPI Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <KpiCard title="Total Suppliers" value={stats.total_suppliers} subtitle={`${stats.active_suppliers} active`} color="blue" />
        <KpiCard title="Average Score" value={stats.average_score?.toFixed(1)} subtitle="Out of 10" color="green" />
        <KpiCard title="Procurement Requests" value={stats.total_procurement_requests} subtitle={`${stats.open_procurement_requests} open`} color="amber" />
        <KpiCard title="Evaluations" value={stats.total_evaluations} subtitle={`${stats.total_quotations} quotations`} color="purple" />
      </div>

      {/* Charts Row 1 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* Supplier Rankings Bar Chart */}
        <div className="bg-white rounded-xl shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Top Supplier Rankings</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={rankings} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" domain={[0, 10]} />
              <YAxis dataKey="name" type="category" width={120} tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="score" fill="#3b82f6" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Risk Distribution Pie */}
        <div className="bg-white rounded-xl shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Risk Distribution</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie data={riskDist} dataKey="count" nameKey="risk_level" cx="50%" cy="50%" outerRadius={100}
                label={({ risk_level, count }) => `${risk_level}: ${count}`}>
                {riskDist.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
              </Pie>
              <Tooltip />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Charts Row 2 */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
        {/* Performance Trends */}
        <div className="bg-white rounded-xl shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Performance Trends</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={trends}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="period" tick={{ fontSize: 11 }} />
              <YAxis domain={[0, 10]} />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="avg_quality" stroke="#3b82f6" name="Quality" strokeWidth={2} />
              <Line type="monotone" dataKey="avg_delivery" stroke="#10b981" name="Delivery" strokeWidth={2} />
              <Line type="monotone" dataKey="avg_overall" stroke="#f59e0b" name="Overall" strokeWidth={2} />
            </LineChart>
          </ResponsiveContainer>
        </div>

        {/* Category Distribution */}
        <div className="bg-white rounded-xl shadow p-6">
          <h3 className="text-lg font-semibold mb-4">Supplier Categories</h3>
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie data={categoryDist} dataKey="count" nameKey="category" cx="50%" cy="50%" innerRadius={50} outerRadius={100}
                label={({ category, count }) => `${category}: ${count}`}>
                {categoryDist.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* Price vs Quality Scatter */}
      <div className="bg-white rounded-xl shadow p-6 mb-6">
        <h3 className="text-lg font-semibold mb-4">Price vs Quality Analysis</h3>
        <ResponsiveContainer width="100%" height={300}>
          <ScatterChart>
            <CartesianGrid />
            <XAxis dataKey="avg_price_score" name="Price Score" domain={[0, 10]} />
            <YAxis dataKey="avg_quality_score" name="Quality Score" domain={[0, 10]} />
            <Tooltip cursor={{ strokeDasharray: '3 3' }}
              content={({ payload }) => {
                if (!payload?.length) return null;
                const d = payload[0].payload;
                return (
                  <div className="bg-white p-3 shadow-lg rounded border text-sm">
                    <p className="font-semibold">{d.supplier_name}</p>
                    <p>Price: {d.avg_price_score}</p>
                    <p>Quality: {d.avg_quality_score}</p>
                  </div>
                );
              }}
            />
            <Scatter data={scatter} fill="#8b5cf6" />
          </ScatterChart>
        </ResponsiveContainer>
      </div>

      {/* Supplier Leaderboard */}
      <div className="bg-white rounded-xl shadow p-6">
        <h3 className="text-lg font-semibold mb-4">Supplier Leaderboard</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="border-b">
                <th className="text-left py-3 px-4">#</th>
                <th className="text-left py-3 px-4">Supplier</th>
                <th className="text-left py-3 px-4">Category</th>
                <th className="text-left py-3 px-4">Score</th>
                <th className="text-left py-3 px-4">Risk</th>
              </tr>
            </thead>
            <tbody>
              {rankings.map((s, i) => (
                <tr key={s.id} className="border-b hover:bg-gray-50">
                  <td className="py-3 px-4 font-medium">{i + 1}</td>
                  <td className="py-3 px-4 font-medium">{s.name}</td>
                  <td className="py-3 px-4 text-gray-500">{s.category}</td>
                  <td className="py-3 px-4">
                    <div className="flex items-center gap-2">
                      <div className="w-24 h-2 bg-gray-200 rounded-full overflow-hidden">
                        <div className="h-full bg-blue-500 rounded-full" style={{ width: `${(s.score / 10) * 100}%` }} />
                      </div>
                      <span>{s.score?.toFixed(1)}</span>
                    </div>
                  </td>
                  <td className="py-3 px-4">
                    <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                      s.risk_level === 'low' ? 'bg-green-100 text-green-700' :
                      s.risk_level === 'medium' ? 'bg-yellow-100 text-yellow-700' :
                      'bg-red-100 text-red-700'
                    }`}>
                      {s.risk_level}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </AppLayout>
  );
}
