'use client';
import { useState, useEffect } from 'react';
import AppLayout from '@/components/layout/AppLayout';
import { api } from '@/lib/api';

export default function SuppliersPage() {
  const [suppliers, setSuppliers] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [filters, setFilters] = useState({ category: '', country: '', risk_level: '' });
  const [form, setForm] = useState({
    name: '', contact_person: '', email: '', phone: '', city: '', country: '',
    category: '', description: '', year_established: '', employee_count: '', is_certified: false,
  });

  const loadSuppliers = () => {
    let url = '/api/suppliers/?';
    if (filters.category) url += `category=${filters.category}&`;
    if (filters.country) url += `country=${filters.country}&`;
    if (filters.risk_level) url += `risk_level=${filters.risk_level}&`;
    api.get(url).then(setSuppliers).catch(console.error);
  };

  useEffect(() => { loadSuppliers(); }, [filters]);

  const handleCreate = async (e) => {
    e.preventDefault();
    const data = { ...form };
    if (data.year_established) data.year_established = parseInt(data.year_established);
    if (data.employee_count) data.employee_count = parseInt(data.employee_count);
    await api.post('/api/suppliers/', data);
    setShowForm(false);
    setForm({ name: '', contact_person: '', email: '', phone: '', city: '', country: '',
      category: '', description: '', year_established: '', employee_count: '', is_certified: false });
    loadSuppliers();
  };

  const categories = [...new Set(suppliers.map(s => s.category).filter(Boolean))];
  const countries = [...new Set(suppliers.map(s => s.country).filter(Boolean))];

  return (
    <AppLayout>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold">Suppliers</h1>
          <p className="text-gray-500">Manage supplier database</p>
        </div>
        <div className="flex gap-3">
          <a href="/api/reports/suppliers/excel" className="px-4 py-2 bg-green-600 text-white rounded-lg text-sm hover:bg-green-700">Export Excel</a>
          <a href="/api/reports/suppliers/pdf" className="px-4 py-2 bg-red-600 text-white rounded-lg text-sm hover:bg-red-700">Export PDF</a>
          <button onClick={() => setShowForm(!showForm)} className="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm hover:bg-blue-700">
            + Add Supplier
          </button>
        </div>
      </div>

      {/* Filters */}
      <div className="bg-white rounded-xl shadow p-4 mb-6 flex gap-4 flex-wrap">
        <select value={filters.category} onChange={e => setFilters({...filters, category: e.target.value})}
          className="px-3 py-2 border rounded-lg text-sm">
          <option value="">All Categories</option>
          {categories.map(c => <option key={c} value={c}>{c}</option>)}
        </select>
        <select value={filters.country} onChange={e => setFilters({...filters, country: e.target.value})}
          className="px-3 py-2 border rounded-lg text-sm">
          <option value="">All Countries</option>
          {countries.map(c => <option key={c} value={c}>{c}</option>)}
        </select>
        <select value={filters.risk_level} onChange={e => setFilters({...filters, risk_level: e.target.value})}
          className="px-3 py-2 border rounded-lg text-sm">
          <option value="">All Risk Levels</option>
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
        </select>
      </div>

      {/* Add Supplier Form */}
      {showForm && (
        <div className="bg-white rounded-xl shadow p-6 mb-6">
          <h3 className="text-lg font-semibold mb-4">Add New Supplier</h3>
          <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <input placeholder="Company Name *" required value={form.name} onChange={e => setForm({...form, name: e.target.value})}
              className="px-4 py-2 border rounded-lg" />
            <input placeholder="Contact Person" value={form.contact_person} onChange={e => setForm({...form, contact_person: e.target.value})}
              className="px-4 py-2 border rounded-lg" />
            <input placeholder="Email" type="email" value={form.email} onChange={e => setForm({...form, email: e.target.value})}
              className="px-4 py-2 border rounded-lg" />
            <input placeholder="Phone" value={form.phone} onChange={e => setForm({...form, phone: e.target.value})}
              className="px-4 py-2 border rounded-lg" />
            <input placeholder="City" value={form.city} onChange={e => setForm({...form, city: e.target.value})}
              className="px-4 py-2 border rounded-lg" />
            <input placeholder="Country" value={form.country} onChange={e => setForm({...form, country: e.target.value})}
              className="px-4 py-2 border rounded-lg" />
            <select value={form.category} onChange={e => setForm({...form, category: e.target.value})}
              className="px-4 py-2 border rounded-lg">
              <option value="">Select Category</option>
              <option value="Electronics">Electronics</option>
              <option value="Raw Materials">Raw Materials</option>
              <option value="IT Services">IT Services</option>
              <option value="Logistics">Logistics</option>
              <option value="Manufacturing">Manufacturing</option>
              <option value="Packaging">Packaging</option>
              <option value="Chemicals">Chemicals</option>
            </select>
            <input placeholder="Year Established" type="number" value={form.year_established} onChange={e => setForm({...form, year_established: e.target.value})}
              className="px-4 py-2 border rounded-lg" />
            <div className="md:col-span-2 flex gap-3">
              <button type="submit" className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">Create</button>
              <button type="button" onClick={() => setShowForm(false)} className="px-6 py-2 bg-gray-200 rounded-lg hover:bg-gray-300">Cancel</button>
            </div>
          </form>
        </div>
      )}

      {/* Supplier Table */}
      <div className="bg-white rounded-xl shadow overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-gray-50">
            <tr>
              <th className="text-left py-3 px-4">Name</th>
              <th className="text-left py-3 px-4">Category</th>
              <th className="text-left py-3 px-4">Country</th>
              <th className="text-left py-3 px-4">Score</th>
              <th className="text-left py-3 px-4">Risk</th>
              <th className="text-left py-3 px-4">Certified</th>
            </tr>
          </thead>
          <tbody>
            {suppliers.map(s => (
              <tr key={s.id} className="border-t hover:bg-gray-50">
                <td className="py-3 px-4 font-medium">{s.name}</td>
                <td className="py-3 px-4 text-gray-500">{s.category}</td>
                <td className="py-3 px-4 text-gray-500">{s.country}</td>
                <td className="py-3 px-4">{s.overall_score?.toFixed(1) || '-'}</td>
                <td className="py-3 px-4">
                  <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                    s.risk_level === 'low' ? 'bg-green-100 text-green-700' :
                    s.risk_level === 'medium' ? 'bg-yellow-100 text-yellow-700' :
                    'bg-red-100 text-red-700'
                  }`}>{s.risk_level}</span>
                </td>
                <td className="py-3 px-4">{s.is_certified ? '✓' : '-'}</td>
              </tr>
            ))}
          </tbody>
        </table>
        {suppliers.length === 0 && (
          <div className="text-center py-12 text-gray-400">No suppliers found</div>
        )}
      </div>
    </AppLayout>
  );
}
