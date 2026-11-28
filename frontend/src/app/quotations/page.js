'use client';
import { useState, useEffect } from 'react';
import AppLayout from '@/components/layout/AppLayout';
import { api } from '@/lib/api';

export default function QuotationsPage() {
  const [requests, setRequests] = useState([]);
  const [selected, setSelected] = useState(null);
  const [quotations, setQuotations] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ supplier_id: '', unit_price: '', total_price: '', delivery_days: '', warranty_months: '0', notes: '' });

  useEffect(() => {
    api.get('/api/procurement/').then(setRequests).catch(console.error);
    api.get('/api/suppliers/').then(setSuppliers).catch(console.error);
  }, []);

  const loadQuotations = (id) => {
    setSelected(id);
    api.get(`/api/procurement/${id}/quotations`).then(setQuotations).catch(console.error);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    await api.post('/api/procurement/quotations', {
      procurement_request_id: selected,
      supplier_id: parseInt(form.supplier_id),
      unit_price: parseFloat(form.unit_price),
      total_price: parseFloat(form.total_price),
      delivery_days: parseInt(form.delivery_days),
      warranty_months: parseInt(form.warranty_months),
      notes: form.notes,
    });
    setShowForm(false);
    loadQuotations(selected);
  };

  const getSupplierName = (id) => suppliers.find(s => s.id === id)?.name || `Supplier ${id}`;

  return (
    <AppLayout>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Quotation Management</h1>
        <p className="text-gray-500">Compare supplier quotations for procurement requests</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Request List */}
        <div className="bg-white rounded-xl shadow p-4">
          <h3 className="font-semibold mb-3">Procurement Requests</h3>
          <div className="space-y-2">
            {requests.map(r => (
              <button key={r.id} onClick={() => loadQuotations(r.id)}
                className={`w-full text-left p-3 rounded-lg text-sm transition-colors ${
                  selected === r.id ? 'bg-blue-50 border-blue-200 border' : 'hover:bg-gray-50 border border-transparent'
                }`}>
                <p className="font-medium">{r.title}</p>
                <p className="text-gray-500 text-xs mt-1">{r.product_category} · ${r.budget?.toLocaleString()}</p>
              </button>
            ))}
          </div>
        </div>

        {/* Quotations */}
        <div className="lg:col-span-2">
          {selected ? (
            <>
              <div className="flex justify-between items-center mb-4">
                <h3 className="font-semibold">Quotations</h3>
                <button onClick={() => setShowForm(!showForm)} className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700">
                  + Submit Quotation
                </button>
              </div>

              {showForm && (
                <div className="bg-white rounded-xl shadow p-6 mb-4">
                  <form onSubmit={handleSubmit} className="grid grid-cols-2 gap-4">
                    <select required value={form.supplier_id} onChange={e => setForm({...form, supplier_id: e.target.value})}
                      className="px-4 py-2 border rounded-lg col-span-2">
                      <option value="">Select Supplier *</option>
                      {suppliers.map(s => <option key={s.id} value={s.id}>{s.name}</option>)}
                    </select>
                    <input placeholder="Unit Price *" type="number" step="0.01" required value={form.unit_price}
                      onChange={e => setForm({...form, unit_price: e.target.value})} className="px-4 py-2 border rounded-lg" />
                    <input placeholder="Total Price *" type="number" step="0.01" required value={form.total_price}
                      onChange={e => setForm({...form, total_price: e.target.value})} className="px-4 py-2 border rounded-lg" />
                    <input placeholder="Delivery Days *" type="number" required value={form.delivery_days}
                      onChange={e => setForm({...form, delivery_days: e.target.value})} className="px-4 py-2 border rounded-lg" />
                    <input placeholder="Warranty (months)" type="number" value={form.warranty_months}
                      onChange={e => setForm({...form, warranty_months: e.target.value})} className="px-4 py-2 border rounded-lg" />
                    <div className="col-span-2 flex gap-3">
                      <button type="submit" className="px-6 py-2 bg-blue-600 text-white rounded-lg">Submit</button>
                      <button type="button" onClick={() => setShowForm(false)} className="px-6 py-2 bg-gray-200 rounded-lg">Cancel</button>
                    </div>
                  </form>
                </div>
              )}

              <div className="space-y-3">
                {quotations.map(q => (
                  <div key={q.id} className="bg-white rounded-xl shadow p-5">
                    <div className="flex justify-between items-start">
                      <div>
                        <p className="font-semibold">{getSupplierName(q.supplier_id)}</p>
                        <div className="flex gap-6 mt-2 text-sm text-gray-600">
                          <span>Unit: <strong>${q.unit_price?.toFixed(2)}</strong></span>
                          <span>Total: <strong>${q.total_price?.toLocaleString()}</strong></span>
                          <span>Delivery: <strong>{q.delivery_days} days</strong></span>
                          <span>Warranty: <strong>{q.warranty_months}mo</strong></span>
                        </div>
                      </div>
                      <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                        q.status === 'accepted' ? 'bg-green-100 text-green-700' :
                        q.status === 'rejected' ? 'bg-red-100 text-red-700' :
                        'bg-blue-100 text-blue-700'
                      }`}>{q.status}</span>
                    </div>
                  </div>
                ))}
                {quotations.length === 0 && (
                  <div className="text-center py-8 text-gray-400">No quotations for this request</div>
                )}
              </div>
            </>
          ) : (
            <div className="flex items-center justify-center h-64 text-gray-400">
              Select a procurement request to view quotations
            </div>
          )}
        </div>
      </div>
    </AppLayout>
  );
}
