'use client';
import { useState, useEffect } from 'react';
import AppLayout from '@/components/layout/AppLayout';
import { api } from '@/lib/api';

export default function ProcurementPage() {
  const [requests, setRequests] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({
    title: '', description: '', product_category: '', quantity: '', budget: '',
    quality_requirements: '',
  });

  const load = () => api.get('/api/procurement/').then(setRequests).catch(console.error);
  useEffect(() => { load(); }, []);

  const handleCreate = async (e) => {
    e.preventDefault();
    await api.post('/api/procurement/', {
      ...form,
      quantity: parseInt(form.quantity),
      budget: parseFloat(form.budget),
    });
    setShowForm(false);
    setForm({ title: '', description: '', product_category: '', quantity: '', budget: '', quality_requirements: '' });
    load();
  };

  const statusColors = {
    open: 'bg-blue-100 text-blue-700',
    evaluating: 'bg-yellow-100 text-yellow-700',
    awarded: 'bg-green-100 text-green-700',
    closed: 'bg-gray-100 text-gray-700',
  };

  return (
    <AppLayout>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Procurement Requests</h1>
          <p className="text-gray-500">Manage procurement workflows</p>
        </div>
        <button onClick={() => setShowForm(!showForm)} className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700">
          + New Request
        </button>
      </div>

      {showForm && (
        <div className="bg-white rounded-xl shadow p-6 mb-6">
          <h3 className="text-lg font-semibold mb-4">New Procurement Request</h3>
          <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <input placeholder="Title *" required value={form.title} onChange={e => setForm({...form, title: e.target.value})}
              className="px-4 py-2 border rounded-lg" />
            <select value={form.product_category} onChange={e => setForm({...form, product_category: e.target.value})}
              required className="px-4 py-2 border rounded-lg">
              <option value="">Product Category *</option>
              <option value="Electronics">Electronics</option>
              <option value="Raw Materials">Raw Materials</option>
              <option value="IT Services">IT Services</option>
              <option value="Logistics">Logistics</option>
              <option value="Manufacturing">Manufacturing</option>
              <option value="Packaging">Packaging</option>
              <option value="Chemicals">Chemicals</option>
            </select>
            <input placeholder="Quantity *" type="number" required value={form.quantity} onChange={e => setForm({...form, quantity: e.target.value})}
              className="px-4 py-2 border rounded-lg" />
            <input placeholder="Budget (USD) *" type="number" required value={form.budget} onChange={e => setForm({...form, budget: e.target.value})}
              className="px-4 py-2 border rounded-lg" />
            <textarea placeholder="Description" value={form.description} onChange={e => setForm({...form, description: e.target.value})}
              className="px-4 py-2 border rounded-lg md:col-span-2" rows={2} />
            <textarea placeholder="Quality Requirements" value={form.quality_requirements} onChange={e => setForm({...form, quality_requirements: e.target.value})}
              className="px-4 py-2 border rounded-lg md:col-span-2" rows={2} />
            <div className="md:col-span-2 flex gap-3">
              <button type="submit" className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">Create</button>
              <button type="button" onClick={() => setShowForm(false)} className="px-6 py-2 bg-gray-200 rounded-lg hover:bg-gray-300">Cancel</button>
            </div>
          </form>
        </div>
      )}

      <div className="grid gap-4">
        {requests.map(r => (
          <div key={r.id} className="bg-white rounded-xl shadow p-6">
            <div className="flex items-start justify-between">
              <div>
                <h3 className="font-semibold text-lg">{r.title}</h3>
                <p className="text-gray-500 text-sm mt-1">{r.description}</p>
              </div>
              <span className={`px-3 py-1 rounded-full text-xs font-medium ${statusColors[r.status]}`}>
                {r.status}
              </span>
            </div>
            <div className="mt-4 flex gap-6 text-sm text-gray-600">
              <span>Category: <strong>{r.product_category}</strong></span>
              <span>Qty: <strong>{r.quantity?.toLocaleString()}</strong></span>
              <span>Budget: <strong>${r.budget?.toLocaleString()}</strong></span>
            </div>
          </div>
        ))}
        {requests.length === 0 && (
          <div className="text-center py-12 text-gray-400">No procurement requests yet</div>
        )}
      </div>
    </AppLayout>
  );
}
